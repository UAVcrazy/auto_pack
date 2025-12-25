#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
命令行版本的软件打包发布工具

这个版本不需要GUI，适合在各种环境下使用
"""

import subprocess
import datetime
import os

class CLIPackager:
    def __init__(self):
        pass
    
    def get_input(self, prompt, required=True, default=None):
        """获取用户输入"""
        # 尝试导入readline以增强输入功能（如果可用）
        try:
            import readline
        except ImportError:
            pass
            
        while True:
            # 如果提供了默认值，在提示中显示
            if default is not None:
                display_prompt = f"{prompt} [默认: {default}]: "
            else:
                display_prompt = f"{prompt}: "
            
            value = input(display_prompt)
            value = value.strip()
            
            # 如果用户没有输入但提供了默认值，使用默认值
            if not value and default is not None:
                return default
            
            if required and not value:
                print("错误：该字段为必填项，请重新输入！")
                continue
            return value
    
    def get_yes_no(self, prompt, default=None):
        """获取是/否输入"""
        # 尝试导入readline以增强输入功能（如果可用）
        try:
            import readline
        except ImportError:
            pass
            
        while True:
            # 如果提供了默认值，在提示中显示
            if default is not None:
                display_default = "Y" if default else "N"
                display_prompt = f"{prompt} [Y/N] [默认: {display_default}]: "
            else:
                display_prompt = f"{prompt} [Y/N]: "
            
            value = input(display_prompt)
            value = value.strip().lower()
            
            # 如果用户没有输入但提供了默认值，使用默认值
            if not value and default is not None:
                return default
            
            if value in ['y', 'yes']:
                return True
            elif value in ['n', 'no']:
                return False
            else:
                print("错误：请输入 Y 或 N！")
    
    def get_release_note(self):
        """获取发布说明，支持两种输入模式"""
        # 尝试导入readline以增强输入功能（如果可用）
        try:
            import readline
        except ImportError:
            pass
        
        # 询问用户选择输入模式
        mode = self.get_input("请选择发布说明输入模式 (1-简单模式, 2-详细模式)", required=True)
        
        if mode == '1':
            # 简单模式：单行输入
            print("\n简单模式 - 请输入发布说明（单行）：")
            try:
                return input().strip()
            except KeyboardInterrupt:
                print("\n输入已取消！")
                return None
        elif mode == '2':
            # 详细模式：多行输入
            print("\n详细模式 - 请输入发布说明（每行一条更新内容）：")
            print("- 输入完成后按Ctrl+D结束输入（Windows按Ctrl+Z回车）")
            print("- 输入'q'并按回车可取消输入")
            print("- 输入每完成一项更新内容后按回车")
            print("")
            
            lines = []
            try:
                while True:
                    # 使用提示符增强用户体验
                    prompt = "更新内容: " if not lines else "继续添加: "
                    line = input(prompt)
                    
                    if line.strip().lower() == 'q':
                        print("输入已取消！")
                        return None
                    
                    if line:  # 只添加非空行
                        lines.append(line)
            except EOFError:
                # 用户按Ctrl+D结束输入
                print("\n")
            except KeyboardInterrupt:
                print("\n输入已取消！")
                return None
            
            return '\n'.join(lines).strip()
        else:
            print("错误：无效的输入模式！")
            return self.get_release_note()  # 递归调用，重新选择模式
    
    def run_packaging(self):
        """执行打包流程"""
        print("=" * 50)
        print("软件打包发布工具")
        print("=" * 50)
        
        # 获取输入参数
        platform = self.get_input("请输入Platform", required=True)
        customer = self.get_input("请输入Customer", required=True)
        version = self.get_input("请输入软件版本号", required=True)
        cpu = self.get_input("请输入CPU主芯片型号", required=False, default="ik318")
        
        # 获取可选参数
        use_debug_mode = self.get_yes_no("是否使用调试模式", default=False)
        
        print("\n")
        release_note = self.get_release_note()
        
        if release_note is None:
            print("打包流程已取消！")
            return False
        
        if not release_note:
            print("错误：发布说明不能为空！")
            return False
        
        print("\n" + "=" * 50)
        print("即将执行打包操作")
        print("=" * 50)
        print(f"Platform: {platform}")
        print(f"Customer: {customer}")
        print(f"版本号: {version}")
        print(f"CPU型号: {cpu}")
        print(f"调试模式: {'是' if use_debug_mode else '否'}")
        print("发布说明: ")
        print(release_note)
        print("=" * 50)
        
        # 确认打包
        confirm = self.get_yes_no("是否确认打包")
        if not confirm:
            print("打包流程已取消！")
            return False
        
        try:
            # 构建命令
            cmd = ["./build_pck", "-p", platform, "-c", customer, "-v", version, "-a", cpu]
            
            # 添加可选参数
            if use_debug_mode:
                cmd.append("-d")
            
            print("\n正在执行打包命令...")
            print(f"命令: {' '.join(cmd)}")
            print("=" * 50)
            print("打包输出:")
            print("=" * 50)
            
            # 执行打包命令，实时显示输出
            process = subprocess.Popen(
                cmd, 
                stdout=subprocess.PIPE, 
                stderr=subprocess.STDOUT,  # 将stderr重定向到stdout
                shell=False, 
                text=True, 
                bufsize=1  # 行缓冲
            )
            
            # 实时读取并显示输出
            for line in process.stdout:
                print(line, end='')
            
            # 等待命令完成并获取返回码
            process.wait()
            
            print("=" * 50)
            
            if process.returncode == 0:
                print("\n" + "=" * 50)
                print("打包成功！")
                print("=" * 50)
                
                # 更新发布说明文件
                if self.update_release_note_file(platform, customer, version, release_note):
                    pass
                
                return True
            else:
                print("\n" + "=" * 50)
                print(f"打包失败！返回码: {process.returncode}")
                print("=" * 50)
                return False
                
        except Exception as e:
            print("\n" + "=" * 50)
            print("执行打包命令时发生错误:")
            print(str(e))
            print("=" * 50)
            return False
    
    def update_release_note_file(self, platform, customer, version, release_note):
        """更新发布说明文件"""
        try:
            # 获取当前日期
            current_date = datetime.datetime.now().strftime("%Y-%m-%d")
            
            # 构建发布记录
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
            
            print(f"发布说明已成功更新到 {release_note_file} 文件！")
            return True
        except Exception as e:
            print("更新发布说明文件时发生错误:")
            print(str(e))
            return False

def main():
    """主函数"""
    packager = CLIPackager()
    
    while True:
        success = packager.run_packaging()
        
        print("\n")
        again = packager.get_yes_no("是否继续打包")
        if not again:
            break
    
    print("\n感谢使用软件打包发布工具！")

if __name__ == "__main__":
    main()
