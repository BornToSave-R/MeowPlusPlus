![Meow++ · 逻辑是骨架，可爱是灵魂。](assets/banner.png)

# <img src="assets/logo.svg" alt="" width="46" align="absmiddle"> Meow++ · MPP

喵！如果一只猫来写 Hello World，它会在句末敲分号，还是叫一声「嗷」？

Meow++ 是一门以 C++17 为后端的实验性编程语言。来试试第一段猫猫代码吧，记得用 UTF-8 编码保存为 `hello.meow`。

```meow
小猫整数 main() 喵
    小猫输出 吐出 "你好，世界！喵～" 吐出 小猫换行 嗷
    返回 0 嗷
呜
```

记住这三声猫叫就能看懂程序的结构啦！

`喵` 打开代码块，`呜` 关闭代码块，`嗷` 结束语句。

编译器先检查结构、作用域和部分类型，再生成 C++，最后调用本机编译器。

当前为 **1.0.0-rc.2**，使用 MIT 许可证。语法仍可能调整。想留下一枚猫爪印？从 [已知限制](#已知限制) 和 [贡献指南](CONTRIBUTING.md) 开始。

## 让第一段程序跑起来喵！

下载并解压源码，进入包含 `meowc.py` 的目录。Python 3.10 或更高版本即可检查源文件、生成 C++。编译可执行程序还需要支持 C++17 的编译器。

| 环境 | 建议工具 |
| --- | --- |
| Windows | 安装 Visual Studio C++ Build Tools，在 Developer PowerShell 中使用 MSVC，或把 LLVM-MinGW / MinGW-w64 的 bin 目录加入当前终端 PATH |
| macOS | 运行 `xcode-select --install` 安装 Apple Clang |
| Linux | 安装 GCC 的 g++ 或 Clang 的 clang++ 及 C++ 标准库 |

### Windows PowerShell

```powershell
py -3 meowc.py examples/hello.meow --check
py -3 meowc.py examples/hello.meow -o hello.exe
.\hello.exe
```

没有 py 启动器时可改用 `python` 或 `uv run --no-project python`。

### macOS / Linux

```sh
python3 meowc.py examples/hello.meow --check
python3 meowc.py examples/hello.meow -o hello
./hello
```

看到 `你好，世界！喵～` 了吗？恭喜，你的第一只程序猫已经会打招呼了！

仓库里的 [Hello World](examples/hello.meow) 用类和命名空间写出了同一句问候。想再走一步，试试 [数到三](examples/count.meow)、[循环求和](examples/loops.meow)、[条件分支](examples/logic.meow) 和 [函数调用](examples/functions.meow)。

### 安装命令行工具

在虚拟环境内执行 `python -m pip install .`，或将点号替换为下载的 wheel 路径。安装后即可用 `meowc` 代替 `python meowc.py`。示例和词元表随源码分发。只运行你信任的源文件。

## 在 VS Code 里写猫猫代码

1. 下载 VSIX，或在源码目录执行 `python tools/build_vsix.py` 自行生成，无需 Node.js。生成文件位于 dist 目录。
2. 在 VS Code 的扩展视图点击右上角的 **… → 从 VSIX 安装**，选择文件。若之前将 *.meow 绑定到了 C++，请取消绑定并重新打开文件。
3. 打开可信的项目文件夹，选中一个 .meow 文件。右下角应显示 **Meow++**。键入 `main` 可选择入口模板，键入 `小猫` 可查看补全。悬停查看对应的 C++ 拼写。
4. 点击编辑器右上角的运行按钮，或执行命令 **Meow++: 运行当前文件**。源码仓库还提供 **Ctrl+Shift+B** 构建任务。运行器在临时目录编译，退出后清理临时程序。

扩展内置前端和词元表，仍需本机 Python 和 C++ 工具链。Windows 优先查找用户目录下的 .local/bin/uv.exe，再尝试 py -3。其他系统默认 python3。可在 VS Code 用户设置中把 `meowpp.python` 指向解释器的完整路径。使用 MSVC 时从开发者命令行启动 VS Code。

## 猫猫语小词典

| Meow++ | C++ | 含义 |
| --- | --- | --- |
| 小猫整数、 小猫字符串 | int、std::string | 声明类型 |
| 变成、等于 | =、== | 赋值、相等比较 |
| 如果、否则、当 | if、else、while | 控制流 |
| 大于喵、小或等喵 | >、<= | 比较 |
| 猫的 | :: | 作用域限定 |
| 小猫输出 吐出 | std::cout << | 输出 |
| 返回 | return | 从函数返回 |

标识符可以混用中文和拉丁字母。词与词之间建议留空格。写 `x 大于喵 5` 表示比较，`x大于喵5` 是一个完整名字。写 `n 猫的 value` 表示作用域限定。字符串、注释和预处理指令中的词保持原样。源码中请用喵、呜、嗷代替原生花括号和分号。

更多示例见 [语言设计](LANGUAGE_DESIGN.md)、[词法说明](LEXICAL_SPEC.md) 和 [完整词元表](TOKENS.json)。

## 常用选项

| 参数 | 用途 |
| --- | --- |
| --check | 只做前端检查，适合快速定位错误 |
| --verify | 再调用 C++ 编译器检查生成的代码，不链接 |
| --emit-cpp out.cpp | 保存翻译结果，方便对照学习 |
| -o 路径 | 编译并保存可执行文件 |
| --keep-cpp | 后端成功后保留生成的 C++ 文件 |
| --compiler 路径 | 指定编译器，例如 clang++、g++ 或 cl |
| --static | Windows 静态链接运行时，减少对 MinGW DLL 的依赖 |
| --mood serious | 使用简洁诊断。默认使用猫猫风格 |

## 程序在咬你喵？

- **中文乱码**　用 VS Code 右下角的编码菜单选择“通过编码重新打开 → UTF-8”。先别保存乱码。Windows 终端可运行 `chcp 65001`，扩展运行器会临时切换代码页。
- **程序无法启动**　Windows 错误 0xC0000135 常见于运行时 DLL 缺失。尝试添加 --static 重编，或在包含工具链 bin 的终端运行。
- **E1007**　听听看，上一条语句是不是少了一声 `嗷`？打开 [故意出错的例子](examples/broken_missing_semicolon.meow) 练习定位。
- **检查通过但编译失败**　再跑 --verify，查看 C++ 后端诊断。生成代码使用 #line 映射源文件行号，列号可能有偏差。

## 已知限制

前端只实现部分声明、类型、重载和模板检查。初始化列表暂未支持，复杂 C++ 语义由后端验证。VS Code 检查当前文件，暂不提供跨文件跳转或调试器。跨平台支持情况以实际 CI 结果为准。

[变更记录](CHANGELOG.md) · [发布检查](RELEASE.md) · [MIT 许可证](LICENSE)
