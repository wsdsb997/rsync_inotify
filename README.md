# 实时文件同步工具 (Rsync Replicator)

一个基于 `inotify` 和 `rsync` 的实时文件同步工具，可监控本地目录变化并自动同步到远程 rsync 服务器，支持远程 rsyncd 服务的自动化配置。

## 功能特性

- **实时监控**：利用 `inotifywait` 监听目录内文件的创建、修改、删除、移动等事件
- **增量同步**：通过 `rsync` 实现高效的增量传输，自动删除远端多余文件（`--delete`）
- **远程服务配置**：内置 SSH 远程配置模块，可一键配置目标服务器的 `rsyncd` 服务
- **防抖处理**：事件触发后短暂延迟，避免短时间内多次同步
- **优雅退出**：捕获 SIGINT/SIGTERM 信号，自动终止监控进程
- **日志记录**：同时输出到控制台和 `rsync.log` 文件

## 系统要求

- **操作系统**：Linux（依赖 `inotifywait`）
- **Python**：3.6 及以上
- **依赖组件**：
  - `rsync` 客户端
  - `inotify-tools`（提供 `inotifywait` 命令）
  - Python 包：`paramiko`

## 安装

1. 安装系统依赖：

bash

```
# CentOS / RHEL
yum install -y rsync inotify-tools

# Ubuntu / Debian
apt-get update && apt-get install -y rsync inotify-tools
```



1. 安装 Python 依赖：

bash

```
pip install paramiko
```



1. 克隆仓库并赋予执行权限：

bash

```
git clone https://github.com/yourusername/rsync-replicator.git
cd rsync-replicator
chmod +x rsync.py
```



## 配置说明

### 1. 远程 rsyncd 服务（首次部署）

脚本内置了远程配置函数 `setup_rsyncd_conf`，可自动在目标服务器上创建：

- 目录 `/backup`
- 配置文件 `/etc/rsyncd.conf`
- 密码文件 `/etc/rsyncd.secrets`（格式 `rsync_user:密码`）

> **注意**：该函数默认写死在 `main()` 中，且包含硬编码的 IP 和密码。**生产环境请修改或移除**，建议手动配置 rsyncd 服务，或改用更安全的参数传递方式。

### 2. 客户端密码文件

运行脚本时，会交互式提示输入 rsync 服务端密码，并自动生成 `./rsync_client.pwd`（权限 600）。

## 使用方法

### 命令行参数

| 参数       | 必填 | 默认值      | 说明                                 |
| :--------- | :--- | :---------- | :----------------------------------- |
| `--dest`   | 是   | 无          | 备份服务器 IP 地址                   |
| `--watch`  | 否   | `/root/nfs` | 需要监控的本地目录                   |
| `--module` | 否   | `backup`    | rsync 模块名称（需与服务器配置一致） |

### 示例

bash

```
# 监控 /data/www 目录，同步到 192.168.1.100 的 backup 模块
python rsync.py --dest 192.168.1.100 --watch /data/www --module backup

# 使用默认目录 /root/nfs 和模块 backup
python rsync.py --dest 192.168.1.100
```



运行后，输入 rsync 服务端密码，脚本将开始监听目录变化并自动同步。

### 停止程序

按 `Ctrl + C` 或发送 `SIGTERM` 信号即可优雅退出。

## 目录结构

text

```
.
├── rsync.py            # 主程序
├── rsync.log           # 运行日志（自动生成）
└── rsync_client.pwd    # 客户端密码文件（自动生成，权限600）
```



## 安全建议

- 密码文件使用 `0o600` 权限，仅当前用户可读写
- 远程 rsyncd 配置文件建议限制访问 IP（`hosts allow`）
- 不要在代码中硬编码密码，建议通过环境变量或交互式输入传递
- 生产环境建议使用 SSH 密钥认证替代密码

## 故障排查

### 1. `inotifywait: command not found`

请安装 `inotify-tools` 包。

### 2. rsyn实时文件同步工具 (Rsync Replicator)

一个基于 `inotify` 和 `rsync` 的实时文件同步工具，可监控本地目录变化并自动同步到远程 rsync 服务器，支持远程 rsyncd 服务的自动化配置。

## 功能特性

- **实时监控**：利用 `inotifywait` 监听目录内文件的创建、修改、删除、移动等事件
- **增量同步**：通过 `rsync` 实现高效的增量传输，自动删除远端多余文件（`--delete`）
- **远程服务配置**：内置 SSH 远程配置模块，可一键配置目标服务器的 `rsyncd` 服务
- **防抖处理**：事件触发后短暂延迟，避免短时间内多次同步
- **优雅退出**：捕获 SIGINT/SIGTERM 信号，自动终止监控进程
- **日志记录**：同时输出到控制台和 `rsync.log` 文件

## 系统要求

- **操作系统**：Linux（依赖 `inotifywait`）
- **Python**：3.6 及以上
- **依赖组件**：
  - `rsync` 客户端
  - `inotify-tools`（提供 `inotifywait` 命令）
  - Python 包：`paramiko`

## 安装

1. 安装系统依赖：

bash

```
# CentOS / RHEL
yum install -y rsync inotify-tools

# Ubuntu / Debian
apt-get update && apt-get install -y rsync inotify-tools
```



1. 安装 Python 依赖：

bash

```
pip install paramiko
```



1. 克隆仓库并赋予执行权限：

bash

```
git clone https://github.com/yourusername/rsync-replicator.git
cd rsync-replicator
chmod +x rsync.py
```



## 配置说明

### 1. 远程 rsyncd 服务（首次部署）

脚本内置了远程配置函数 `setup_rsyncd_conf`，可自动在目标服务器上创建：

- 目录 `/backup`
- 配置文件 `/etc/rsyncd.conf`
- 密码文件 `/etc/rsyncd.secrets`（格式 `rsync_user:密码`）

> **注意**：该函数默认写死在 `main()` 中，且包含硬编码的 IP 和密码。**生产环境请修改或移除**，建议手动配置 rsyncd 服务，或改用更安全的参数传递方式。

### 2. 客户端密码文件

运行脚本时，会交互式提示输入 rsync 服务端密码，并自动生成 `./rsync_client.pwd`（权限 600）。

## 使用方法

### 命令行参数

| 参数       | 必填 | 默认值      | 说明                                 |
| :--------- | :--- | :---------- | :----------------------------------- |
| `--dest`   | 是   | 无          | 备份服务器 IP 地址                   |
| `--watch`  | 否   | `/root/nfs` | 需要监控的本地目录                   |
| `--module` | 否   | `backup`    | rsync 模块名称（需与服务器配置一致） |

### 示例

bash

```
# 监控 /data/www 目录，同步到 192.168.1.100 的 backup 模块
python rsync.py --dest 192.168.1.100 --watch /data/www --module backup

# 使用默认目录 /root/nfs 和模块 backup
python rsync.py --dest 192.168.1.100
```



运行后，输入 rsync 服务端密码，脚本将开始监听目录变化并自动同步。

### 停止程序

按 `Ctrl + C` 或发送 `SIGTERM` 信号即可优雅退出。

## 目录结构

text

```
.
├── rsync.py            # 主程序
├── rsync.log           # 运行日志（自动生成）
└── rsync_client.pwd    # 客户端密码文件（自动生成，权限600）
```



## 安全建议

- 密码文件使用 `0o600` 权限，仅当前用户可读写
- 远程 rsyncd 配置文件建议限制访问 IP（`hosts allow`）
- 不要在代码中硬编码密码，建议通过环境变量或交互式输入传递
- 生产环境建议使用 SSH 密钥认证替代密码

## 故障排查

### 1. `inotifywait: command not found`

请安装 `inotify-tools` 包。

### 2. rsync 连接失败

- 检查目标服务器 rsyncd 服务是否运行：`systemctl status rsyncd`
- 确认防火墙开放了 873 端口
- 验证密码文件路径和权限

### 3. 同步超时

- 检查网络连接
- 适当增加 `subprocess.run(timeout=...)` 的值

## 改进方向（欢迎 PR）

- 将远程配置改为独立脚本或命令行参数
- 支持多目录监控
- 添加配置文件支持（YAML/JSON）
- 增加同步失败重试机制
- 支持 systemd 服务化

### c 连接失败

- 检查目标服务器 rsyncd 服务是否运行：`systemctl status rsyncd`
- 确认防火墙开放了 873 端口
- 验证密码文件路径和权限

### 3. 同步超时

- 检查网络连接
- 适当增加 `subprocess.run(timeout=...)` 的值

## 改进方向（欢迎 PR）

- 将远程配置改为独立脚本或命令行参数
- 支持多目录监控
- 添加配置文件支持（YAML/JSON）
- 增加同步失败重试机制
- 支持 systemd 服务化