import os
import sys
import subprocess
import argparse
import logging
import paramiko
import time
import signal
from pathlib import Path


#
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler('./rsync.log'),logging.StreamHandler()]
)
logger = logging.getLogger(__name__)

#实时文件系统
class RsyncReplicator:
    def __init__(self,watch_dir:str,dest_ip:str,rsync_module:str):
        self.watch_dir = Path(watch_dir)  #转换成Path对象,监听目标
        self.dest_ip = dest_ip  #rsync服务器的主机名
        self.rsync_module = rsync_module  #备份到rsync服务器上的地址
        self.process = None  #inotifywait监听的结果
    def setup_rsync_client_password(self,password_file='./rsync_client.pwd'):
        #配置rsync客户端密码
        mypass = input('请输入你准备的登录服务端的密码：')
        with open(password_file,'w') as f:
            f.write(mypass + '\n')  #在这输入你的密码
        os.chmod(password_file,0o600)  #修改文件权限，0o是必须的

    def start_watch(self):
        #启动inotify监听
        cmd = [
            'inotifywait','-m','-r',
            '--timefmt','%Y-%m-%d %H:%M:%S',
            '--format','%T|%w|%f|%e',
            '-e','modify,create,delete,move',
            str(self.watch_dir)
        ]

        logging.info(f"开始监听目录：{self.watch_dir}")
        self.process = subprocess.Popen(cmd,stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE,text=True,bufsize=1) #执行cmd的命令

        #优雅退出处理
        signal.signal(signal.SIGTERM,self._signal_handler) #调用信号处理函数_signal_handler
        signal.signal(signal.SIGINT,self._signal_handler)

        for line in iter(self.process.stdout.readline,''):
            if line:
                # 该函数处理监听目标变化，由于inotifywait进程不结束，这个循环会阻塞直到有新的值
                self._handle_event(line.strip())

    def _handle_event(self,event_line:str):
        #处理文件变化事件
        timestamp,path,filename,event = event_line.split('|') #将监听到的状态信息传给几个变量

        #避免短时间内重复同步(监听到的状态信息可能是好几行，这个的意义是在第一行出现的时候睡眠0.5s，
        # 这时候inotifywait这一次的状态信息已经输出完了，就不会重复同步)
        time.sleep(0.5)

        logger.info(f'检测到变化：{event} - {path}{filename}')
        self._sync_to_remote()  #执行rsync同步

    def _sync_to_remote(self):
        #执行rsync同步,从本地同步到rsync服务器上
        rsync_cmd = [
            'rsync','-avz','--delete',
            '--password-file=./rsync_client.pwd',
            f'{self.watch_dir}',
            f'rsync://rsync_user@{self.dest_ip}/{self.rsync_module}'
        ]
        try:
            result = subprocess.run(
                rsync_cmd,
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                logger.info("同步成功")
            else:
                logger.error(f"同步失败：{result.stderr}")
        except subprocess.TimeoutExpired:
            logger.error("同步超时")

    def _signal_handler(self,signum,frame):  # ?
        #信号处理
        logger.info("收到退出信号，停止监听")
        if self.process:
            self.process.terminate()
        sys.exit(0)

def setup_rsyncd_conf(dest_ip:str,username:str,password:str):
    #配置远程rsyncd服务
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    try:
        ssh.connect(dest_ip,username=username,password=password)

        #生成rsyncd.conf配置文件
        conf_content = f"""
[backup]
    path = /backup
    comment = Backup Server
    read only = no
    auth users = rsync_user
    secrets file = /etc/rsyncd.secrets
    hosts allow = 1.202.0.0/24,47.95.37.161
    uid = root
    gid = root
""" #backup是我的模块名和地址，建议写自己的模块名和地址，secrets file是自己写的存放用户名:密码的文件路径
        ssh.exec_command('mkdir -p /backup')
        #创建密码文件
        stdin,stdout,stderr = ssh.exec_command(
            f'''echo "rsync_user:{password}" > /etc/rsyncd.secrets && 
            chmod 600 /etc/rsyncd.secrets &&
            systemctl restart rsyncd'''
        )

        #创建配置文件
        with ssh.open_sftp() as sftp:
            with sftp.open('/etc/rsyncd.conf','w') as f:
                f.write(conf_content)

        logger.info(f"备份服务器 {dest_ip} rsyncd配置完成")

    except Exception as e:
        logger.error(f'配置备份服务器失败：{e}')
        raise
    finally:
        ssh.close()

def main():
    setup_rsyncd_conf('47.99.245.175', 'root', 'Shl3036975332.')

    parser = argparse.ArgumentParser(description='实时文件同步工具')
    parser.add_argument('--dest', required=True, help='备份服务器IP')
    parser.add_argument('--watch', default='/root/nfs', help='监听目录')
    parser.add_argument('--module', default='backup', help='rsync模块名')
    args = parser.parse_args()

    # 检查监听目录
    if not os.path.exists(args.watch):
        os.makedirs(args.watch, exist_ok=True)
        logger.info(f'创建监听目录：{args.watch}')

    # 初始化同步器
    replicator = RsyncReplicator(args.watch, args.dest, args.module)
    try:
        replicator.setup_rsync_client_password()
        replicator.start_watch()
    except KeyboardInterrupt:
        logger.info('用户中断程序')
    except Exception as e:
        logger.error(f'程序异常:{e}')
        sys.exit(1)

if __name__ == '__main__':
    main()


