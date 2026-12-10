使用ChatGPT完成

# nand2tetris VM Translator（Chapter 7 & 8）

## 1. 專案簡介

本專案實作 nand2tetris Chapter 7 與 Chapter 8 的 Virtual Machine Translator，使用 Python 將 VM（Virtual Machine）指令轉換成 Hack Assembly 語言。

VM Translator 負責解析 VM 指令，並依照指令類型產生對應的 Hack Assembly 程式碼，最後輸出 `.asm` 檔案，供 Hack CPU Emulator 執行。

## 2. 開發環境

| 項目 | 使用環境 |
|---|---|
| 作業系統 | Windows |
| 程式語言 | Python 3.12 |
| 開發工具 | Visual Studio Code |
| 執行環境 | PowerShell |
| 測試工具 | Hack CPU Emulator |

## 3. 專案架構

```text
w11/
├── VMTranslator.py
├── test/
│   ├── SimpleAdd.vm
│   ├── StackTest.vm
│   ├── MemoryTest.vm
│   └── FlowTest.vm
├── FunctionTest/
│   ├── Sys.vm
│   └── SimpleFunction.vm
├── NestedCall/
│   └── Sys.vm
└── FibonacciElement/
    ├── Main.vm
    └── Sys.vm
```

## 4. 支援功能

### Chapter 7：Stack Arithmetic

支援算術與邏輯運算：

- add
- sub
- neg
- eq
- gt
- lt
- and
- or
- not

支援記憶體存取指令：

- push
- pop

支援的 Memory Segments：

- constant
- local
- argument
- this
- that
- temp
- pointer
- static

### Chapter 8：Program Flow & Function Calls

支援流程控制：

- label
- goto
- if-goto

支援函式呼叫相關指令：

- function
- call
- return

另外，目錄模式會加入 Bootstrap Code：

1. 將 Stack Pointer（SP）初始化為 256。
2. 呼叫 Sys.init 作為程式進入點。

## 5. 執行方式

### 單一 VM 檔案

在 PowerShell 進入專案目錄：

```powershell
cd C:\Py269\3\_co\w11
```

執行：

```powershell
python VMTranslator.py test\SimpleAdd.vm
```

程式會在原 VM 檔案所在位置產生對應的 `.asm` 檔案。

### 多個 VM 檔案

若資料夾包含多個 VM 檔案，使用資料夾路徑執行：

```powershell
python VMTranslator.py FibonacciElement
```

程式會翻譯資料夾內的 VM 檔案，並產生：

```text
FibonacciElement/
└── FibonacciElement.asm
```

目錄模式會加入 Bootstrap Code。

## 6. 測試結果

本專案使用 Hack CPU Emulator 進行測試，確認產生的 Assembly 能夠正確執行。

| 測試項目 | 測試內容 | 結果 |
|---|---|---|
| SimpleAdd | 基本加法運算 | 通過 |
| StackTest | 算術與邏輯運算 | 通過 |
| MemoryTest | Temp、Pointer、Static 存取 | 通過 |
| FlowTest | Label、Goto、If-Goto | 通過 |
| FunctionTest | Function、Call、Return | 通過 |
| NestedCall | 巢狀函式呼叫 | 通過 |
| FibonacciElement | 遞迴與 Bootstrap | 通過 |

### 重要測試結果

**SimpleAdd**

- RAM[0] = 257
- RAM[256] = 15

**MemoryTest**

- RAM[5] = 10
- RAM[3] = 21
- RAM[4] = 22
- RAM[16] = 23

**FlowTest**

- RAM[5] = 3
- RAM[256] = 3

**FunctionTest**

- RAM[5] = 30

**NestedCall**

- RAM[5] = 385

**FibonacciElement**

- RAM[256] = 3

以上測試均已在 Hack CPU Emulator 中確認正常。

## 7. 專案學習心得

透過本專案，實作了 VM 指令解析與 Hack Assembly 程式碼產生的流程，並進一步理解 Stack、Memory Segment、函式呼叫與返回機制。

Chapter 7 著重於堆疊運算及記憶體存取；Chapter 8 則進一步處理程式流程控制、函式呼叫、巢狀呼叫及 Bootstrap 初始化。

透過不同測試程式驗證翻譯結果，也加深了對虛擬機器運作方式及底層記憶體管理的理解。

## 8. 參考資料

- [nand2tetris 官方網站](https://www.nand2tetris.org/)
- [Project 7：Virtual Machine I - Stack Arithmetic](https://www.nand2tetris.org/project07)
- [Project 8：Virtual Machine II - Program Control](https://www.nand2tetris.org/project08)
- [nand2tetris 官方 GitHub](https://github.com/nand2tetris/projects)
