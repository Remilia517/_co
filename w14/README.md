使用ChatGPT完成

# 計算機結構 — 學期學習總結（nand2tetris）

## 1. 課程簡介

這學期透過 **nand2tetris（From Nand to Tetris）**，從最基礎的邏輯閘開始，逐步建構算術邏輯單元、記憶體、CPU、組譯器、虛擬機器、Jack 編譯器與作業系統。課程最大的特色，是不只學習如何使用電腦，也實際理解電腦內部各層如何組合，以及高階程式如何一路轉換成硬體能執行的機器指令。

本學期的學習方向可以分成兩個方向：

- **由下而上建構硬體**：從 NAND 與基本邏輯閘，逐步完成 ALU、暫存器、RAM、CPU 與整台 Hack Computer。
- **由上而下建構軟體**：從 Hack 機器語言開始，完成 Assembler、VM Translator、Jack Compiler，最後理解 Jack OS 的服務與實作。

## 2. 整學期學習內容

| 章節 | 主題 | 學習重點 |
|---|---|---|
| 01 | Boolean Logic | 從 NAND 出發，組合 NOT、AND、OR、XOR、MUX、DMUX 等邏輯閘。 |
| 02 | Boolean Arithmetic | 建構 Half Adder、Full Adder、加法器與 ALU，理解二進位算術運算。 |
| 03 | Sequential Logic | 使用時脈與循序邏輯建構 Bit、Register、RAM 與 Program Counter。 |
| 04 | Machine Language | 認識 Hack 指令格式、A-instruction、C-instruction、符號與組合語言程式。 |
| 05 | Computer Architecture | 將 CPU、Memory 與指令執行流程整合成 Hack Computer。 |
| 06 | Assembler | 理解組譯器如何將符號化的 Hack Assembly 轉換成機器碼。 |
| 07 | VM I：Stack Arithmetic | 學習 VM 堆疊運算、算術邏輯指令與記憶體區段存取。 |
| 08 | VM II：Program Control | 學習流程控制、函式宣告、函式呼叫、返回與 Bootstrap。 |
| 09 | High-Level Language | 使用 Jack 語言撰寫高階程式，接觸類別、函式、物件與陣列。 |
| 10 | Compiler I：Syntax Analysis | 進行詞法與語法分析，將 Jack 程式解析成語法結構。 |
| 11 | Compiler II：Code Generation | 使用符號表與 VM 指令產生機制，將 Jack 程式編譯成 VM Code。 |
| 12 | Operating System | 認識 Jack OS，了解數學、記憶體、螢幕、鍵盤、字串、陣列與系統服務。 |

## 3. 從 Compiler 到 Gates：整體運作流程

老師在第 14 週提出的總結方向，是將整學期內容串成一條完整的計算機系統流程：

```text
Jack 高階語言程式
        │
        ▼
OS + Compiler
Jack Compiler 負責將 Jack 程式編譯成 VM 指令；
Jack OS 提供數學、記憶體、輸入、輸出、圖形等系統服務。
        │
        ▼
VM：Virtual Machine
VM Translator 將 VM 指令轉換成 Hack Assembly。
        │
        ▼
Machine：CPU + Memory + Disk + I/O
Assembler 將 Hack Assembly 組譯成 Hack 機器碼，
再由電腦架構執行指令並存取記憶體與輸入輸出。
        │
        ▼
Register + Memory + ALU
CPU 透過暫存器保存資料，ALU 執行算術與邏輯運算，
記憶體保存程式與資料。
        │
        ▼
Gates
由 NAND、NOT、AND、OR、XOR、MUX 等基本邏輯閘，
組合出加法器、ALU、暫存器與更高階的硬體元件。
```

### 3.1 OS + Compiler

Jack 是本課程使用的高階程式語言。程式設計者可以使用變數、運算式、條件判斷、迴圈、函式、類別與物件來描述程式行為。Jack Compiler 解析 Jack 原始碼，並產生 VM 指令。

Jack OS 則提供程式可呼叫的系統服務，例如：

- `Math`：乘法、除法、平方根、絕對值、最大值與最小值等數學功能。
- `Memory`：記憶體讀取、寫入、配置與釋放。
- `Screen`：清除螢幕、設定顏色及繪製像素、線條、矩形與圓形。
- `Output`：游標移動、字元、字串、整數與換行輸出。
- `Keyboard`：讀取按鍵、字元、字串與整數。
- `String`：建立字串、取得長度、讀寫字元及轉換整數值。
- `Array`：建立與管理陣列。
- `Sys`：提供系統停止、錯誤處理與等待等功能。

### 3.2 VM：Virtual Machine

VM 是介於高階語言與機器語言之間的抽象執行層。它使用堆疊與標準化指令描述運算，讓 Jack Compiler 不必直接產生特定硬體的機器碼。

VM Translator 負責將 VM 指令轉換成 Hack Assembly。第 7 章主要處理堆疊算術與記憶體存取，第 8 章則加入流程控制及函式呼叫機制。

### 3.3 Machine：CPU、Memory 與 I/O

Hack Computer 將 CPU、記憶體及輸入輸出等部分整合起來。Assembler 會將 Hack Assembly 指令轉成二進位機器碼，CPU 再依照指令內容讀取資料、執行運算、寫回結果或改變程式執行位置。

課程中透過 Hack Computer 的架構理解指令、資料、記憶體位址與輸入輸出之間的關係。老師提出的 CPU、Memory、Disk、I/O 是觀察完整電腦系統時的重要組成概念；本課程實作的 Hack 平台則以其規格定義的 CPU、記憶體與記憶體映射 I/O 為核心。

### 3.4 Register、Memory 與 ALU

- **Register（暫存器）**：暫時保存 CPU 運算所需的資料或位址。
- **Memory（記憶體）**：保存程式指令及資料，並依位址進行讀寫。
- **ALU（算術邏輯單元）**：執行加法、遞增、AND、OR、NOT 等算術與邏輯運算。

CPU 透過暫存器提供 ALU 輸入，並將運算結果寫回暫存器或記憶體。控制邏輯則決定資料如何流動及下一個要執行的指令。

### 3.5 Gates（邏輯閘）

最底層由 NAND 等基本邏輯閘組成。透過邏輯閘可以建構 MUX、DMUX、加法器、ALU、Bit、Register 與 RAM 等元件。這些元件再逐層組合成 CPU 與完整電腦。因此，高階程式最終能被執行，是因為每一層都能轉換成下一層可理解的結構與訊號。

## 4. 本學期實作成果

除了各章節的 HDL 與 Hack 專案，本學期也完成了數個以 Python 撰寫的工具，將不同抽象層串接起來。

### 4.1 Hack Assembler（組譯器）

檔案位置：`w10/assembler.py`

組譯器讀取 `.asm` 檔案，解析 A 指令與 C 指令，處理標籤及符號，最後輸出 `.hack` 機器碼。這個實作讓我理解組合語言中的符號名稱如何對應到實際的指令位元與記憶體位址。

### 4.2 VM Translator（虛擬機器翻譯器）

檔案位置：`w11/VMTranslator.py`

將 VM 指令轉換成 Hack Assembly，涵蓋：

- 堆疊算術與邏輯運算：`add`、`sub`、`neg`、`eq`、`gt`、`lt`、`and`、`or`、`not`。
- 記憶體存取：`push`、`pop`，以及 `constant`、`local`、`argument`、`this`、`that`、`temp`、`pointer`、`static` 等區段。
- 程式流程：`label`、`goto`、`if-goto`。
- 函式機制：`function`、`call`、`return`。
- 目錄模式的 Bootstrap 初始化與 `Sys.init` 呼叫。

曾使用 SimpleAdd、StackTest、MemoryTest、FlowTest、FunctionTest、NestedCall 與 FibonacciElement 等測試資料進行驗證，並透過 Hack CPU Emulator 檢查執行結果。

### 4.3 Jack Compiler（Jack 編譯器）

檔案位置：`w12/JackCompiler.py`

將 `.jack` 原始碼編譯成 `.vm` 指令。編譯器的主要工作包含 Tokenizer 詞法分析、Compilation Engine 語法分析與程式碼產生、Symbol Table 符號管理，以及 VM 指令輸出。

使用第 11 章提供的六組測試資料夾進行編譯：

| 測試資料夾 | 測試內容方向 |
|---|---|
| Seven | 基本程式與運算 |
| Average | 函式與數值運算 |
| ConvertToBin | 數值轉換與流程控制 |
| ComplexArrays | 陣列與複合運算 |
| Square | 類別、物件與方法呼叫 |
| Pong | 多個類別及物件互動 |

以上測試資料夾均已成功執行編譯並產生 `.vm` 檔案。這代表編譯器能處理這些測試程式並產生 VM 輸出；是否完全符合每一項 VM 執行結果，仍需搭配 VM Emulator 進一步驗證。

### 4.4 Jack OS（作業系統）閱讀與整理

檔案位置：`w13/README.md` 與 `12/` 章節資料。

第 12 章介紹 Jack OS 的 API 與實作方式，包含 Math、Memory、Screen、Output、Keyboard、String、Array、Sys 等類別。透過教材與測試程式，理解高階程式如何使用作業系統服務，以及 OS 如何利用 VM 指令與記憶體映射機制完成底層工作。

## 5. 專案執行與測試流程

整個軟體轉換鏈可整理如下：

```text
Main.jack
    │
    ▼
JackCompiler.py
    │
    ▼
Main.vm
    │
    ▼
VMTranslator.py
    │
    ▼
Main.asm
    │
    ▼
assembler.py
    │
    ▼
Main.hack
    │
    ▼
Hack CPU Emulator
```

各工具的主要用途：

| 工具 | 輸入 | 輸出 |
|---|---|---|
| Jack Compiler | `.jack` | `.vm` |
| VM Translator | `.vm` | `.asm` |
| Assembler | `.asm` | `.hack` |
| Hack CPU Emulator | `.hack` | 執行程式並觀察 CPU、記憶體與輸出結果 |

以上是完整的軟體工具鏈概念。實際測試時，應依照各程式的入口、OS 檔案需求與 Emulator 設定準備輸入資料。

## 6. 從這門課學到什麼？

### 6.1 電腦不是一個不可理解的黑盒子

以前使用電腦時，通常只關心程式能不能執行，以及輸入資料後會得到什麼結果。透過這門課，我開始理解電腦內部的運作是由許多層次組合而成。從 NAND 邏輯閘開始，可以逐步建構加法器、ALU、暫存器、記憶體與 CPU，最後形成可以執行指令的完整系統。

### 6.2 抽象化讓複雜系統更容易設計

每一層都建立在下一層提供的功能上。寫 Jack 程式時不需要直接操作邏輯閘；Jack Compiler 會將程式轉成 VM，VM Translator 再將 VM 轉成組合語言，Assembler 最後產生機器碼。透過分層設計，每個階段只需要處理自己的工作，也讓整個系統更容易理解、實作與除錯。

### 6.3 實作比單純閱讀更能理解原理

實際撰寫 Assembler、VM Translator 與 Jack Compiler，讓我接觸到解析指令、符號管理、記憶體區段、堆疊、函式呼叫及程式碼生成等問題。測試程式出現錯誤時，也需要從輸入、轉換結果及執行狀態逐層檢查，才能找到問題所在。

### 6.4 軟硬體是互相連接的整體

Compiler、VM、Assembler 看起來是軟體工具，但它們的最終目的都是產生硬體能執行的指令。反過來說，CPU、ALU、暫存器與記憶體也不是孤立的元件，而是共同支援程式執行。這讓我理解軟體與硬體並不是完全分開的領域，而是同一個計算機系統的不同層次。

## 7. 課程總結

這學期從最基本的 Gates 開始，逐步學習 Boolean Arithmetic、Sequential Logic、Machine Language、Computer Architecture，再延伸到 Assembler、Virtual Machine、Jack Compiler 與 Jack OS。整體課程讓我建立起從硬體底層到高階程式的完整觀念。

最重要的收穫，是能夠把原本分散的知識串接起來：高階語言經過 Compiler 轉換成 VM，VM 再經過 Translator 轉換成 Assembly，Assembler 產生機器碼，最後由 CPU 使用暫存器、記憶體與 ALU 執行。而 CPU 本身又是由更底層的邏輯閘與循序元件組成。

從 Compiler 一路回到 Gates，讓我對電腦如何運作有更完整的理解，也體會到計算機系統是透過一層一層的抽象與實作建立起來的。

## 8. 專案目錄

本學期 GitHub 專案主要依章節分類，另有個人實作與整理資料：

```text
_co-main/
├── 01/                 # Boolean Logic
├── 02/                 # Boolean Arithmetic
├── 03/                 # Sequential Logic
├── 04/                 # Machine Language
├── 05/                 # Computer Architecture
├── 06/                 # Assembler 相關練習
├── 07/                 # VM I
├── 08/                 # VM II
├── 09/                 # High-Level Language
├── 10/                 # Compiler I：Syntax Analysis
├── 11/                 # Compiler II：Code Generation
├── 12/                 # Operating System
├── w10/                # Python Assembler
├── w11/                # Python VM Translator
├── w12/                # Python Jack Compiler
└── w13/                # Jack OS 閱讀與整理
```

## 9. 參考資料

- [nand2tetris 官方網站](https://www.nand2tetris.org/)
- [The Elements of Computing Systems](https://www.nand2tetris.org/book)
- [nand2tetris 官方 GitHub Projects](https://github.com/nand2tetris/projects)
- [本課程作業 GitHub Repository](https://github.com/ccc115a/co)

---

**課程：計算機結構**  
**學校：國立金門大學**  
**學期：115 學年上學期**
