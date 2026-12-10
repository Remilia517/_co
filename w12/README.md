使用ChatGPT完成

# nand2tetris Project 11 — Jack Compiler（第 12 週）

## 專案說明

本程式以 Python 實作 Jack 語言編譯器，將 `.jack` 原始碼編譯成 nand2tetris VM 指令（`.vm`）。編譯器包含詞法分析、符號表、遞迴下降語法分析及 VM 程式碼生成。

## 開發環境

- Windows
- Python 3.12
- PowerShell
- nand2tetris VM Emulator（執行編譯結果）

## 檔案結構

```text
w12/
├── JackCompiler.py
├── README.md
├── Seven/Main.jack
├── Average/Main.jack
├── ConvertToBin/Main.jack
├── Square/Main.jack
├── Square/Square.jack
├── Square/SquareGame.jack
├── ComplexArrays/Main.jack
└── Pong/
    ├── Main.jack
    ├── Ball.jack
    ├── Bat.jack
    └── PongGame.jack
```

上述 `.jack` 測試程式取自使用者提供的 `_co-main` ZIP 內 `11` 資料夾。

## 編譯器功能

- 詞法分析：關鍵字、符號、整數常數、字串常數及識別字。
- 符號表：管理 `static`、`field`、`argument`、`var` 四種變數種類及索引。
- 語法分析：class、class variable、subroutine、parameter、var、let、if/else、while、do、return、expression、term。
- VM 程式碼生成：算術/邏輯運算、流程控制、函式呼叫、物件方法呼叫、建構子、陣列、字串。
- 支援單一 `.jack` 檔案或整個資料夾。

## 執行方式

在 PowerShell 進入 `w12` 資料夾：

```powershell
cd C:\Py269\3\_co\w12
```

編譯單一檔案：

```powershell
python JackCompiler.py Seven\Main.jack
```

編譯整個資料夾：

```powershell
python JackCompiler.py Pong
```

編譯成功後，會在每個 `.jack` 檔案旁產生同名 `.vm` 檔案。

## 測試方式

依序編譯以下官方 Project 11 測試程式：

```powershell
python JackCompiler.py Seven
python JackCompiler.py ConvertToBin
python JackCompiler.py Square
python JackCompiler.py Average
python JackCompiler.py Pong
python JackCompiler.py ComplexArrays
```

本版本已在開發環境中確認以上六個測試資料夾內的所有 `.jack` 檔案均可成功編譯並產生 `.vm` 檔案。這代表編譯器完成了基本的語法處理與 VM 輸出；仍應使用 nand2tetris VM Emulator 執行各測試程式，確認實際行為符合測試說明。

## 編譯流程

```text
Jack source (.jack)
        ↓
Tokenizer
        ↓
Compilation Engine + Symbol Table
        ↓
VM Writer
        ↓
VM code (.vm)
        ↓
VM Translator（Project 7/8）
        ↓
Hack Assembly (.asm)
```

## 參考資料

- nand2tetris Project 11： https://www.nand2tetris.org/project11
- nand2tetris 官方專案： https://github.com/nand2tetris/projects
