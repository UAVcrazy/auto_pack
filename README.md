# 软件打包发布工具

## 简介
这是一个用于简化软件打包发布流程的命令行工具，使用Python编写，支持Python 3，无需图形界面。

## 功能特点
- 提供友好的命令行界面，避免手动输入复杂命令
- 支持输入platform、customer、软件版本号、CPU主芯片型号
- 支持调试模式选项
- 提供两种发布说明（release note）输入模式：
  - 简单模式：单行输入，适合简短说明
  - 详细模式：多行输入，适合复杂说明
- 自动调用实际的打包脚本并传递参数
- 自动将发布信息追加到 `./platform/$platform/$customer/releasenote.txt` 文件
- 包含完整的错误处理和用户反馈机制
- 支持随时取消操作

## 文件说明

### cli_packager.py
命令行版本的打包工具，使用Python 3编写。

### build_pck
实际的打包脚本，用于执行软件打包操作。

### releasenote.txt
发布说明文件，用于记录每次发布的信息，保存在 `./platform/$platform/$customer/` 目录下。

## 使用方法

### 环境要求
- Python 3
- 无需其他依赖库

### 运行程序
```bash
python cli_packager.py
```

### 操作步骤

1. 启动程序后，按照提示输入以下信息：
   - Platform：平台信息
   - Customer：客户信息
   - 软件版本号：当前发布的软件版本
   - CPU主芯片型号：目标CPU型号（可选，默认：ik318）

2. 选择是否使用调试模式

3. 选择发布说明输入模式：
   ```
   请选择发布说明输入模式 (1-简单模式, 2-详细模式):
   ```
   - 模式1（简单模式）：单行输入发布说明
   - 模式2（详细模式）：每行输入一条更新内容，支持多行输入

4. 确认打包操作，程序会自动：
   - 调用打包脚本 `./build_pck` 并传递所有参数
   - 将发布信息追加到 `./platform/$platform/$customer/releasenote.txt` 文件中

5. 打包完成后，可以选择继续打包或退出程序

## 自定义配置

### 修改发布说明格式
在 `cli_packager.py` 文件中找到 `update_release_note_file` 方法，可以自定义发布说明的格式：

```python
def update_release_note_file(self, platform, customer, version, release_note):
    # 获取当前日期
    current_date = datetime.datetime.now().strftime("%Y-%m-%d")
    
    # 构建发布记录（可以自定义此格式）
    record = """\n========================================
日期: {date}
版本: {version}
更新内容:
{note}
========================================
"""
    formatted_record = record.format(date=current_date, version=version, note=release_note)
    
    # 构建目录路径
    release_note_dir = os.path.join("platform", platform, customer)
    
    # 创建目录（如果不存在）
    os.makedirs(release_note_dir, exist_ok=True)
    
    # 构建文件路径
    release_note_file = os.path.join(release_note_dir, "releasenote.txt")
    
    # 追加到releasenote.txt文件
    with open(release_note_file, "a") as f:
        f.write(formatted_record)
```

## 注意事项
- 确保 `build_pck` 脚本与命令行程序在同一目录下，并且具有执行权限
- 确保程序有创建目录和写入文件的权限
- 如果在详细模式下输入发布说明，完成后按Ctrl+D结束输入（Windows按Ctrl+Z回车）
- 可以随时输入'q'并按回车取消发布说明输入
- 支持使用Ctrl+C取消整个打包流程
- 所有参数输入都支持默认值，提高操作效率