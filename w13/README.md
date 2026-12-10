使用ChatGPT完成

# nand2tetris 第 13 週：Jack Operating System（Project 12）

## 1. 作業目的

本週閱讀 nand2tetris Chapter 12，了解 Jack 作業系統（Jack OS）的設計與運作原理，並整理各 OS 模組如何提供數學運算、動態記憶體管理、文字與圖形輸出、鍵盤輸入、字串及陣列等服務。

Jack OS 是建構在 Jack 語言與 VM 指令之上的軟體層。使用者程式透過固定的 OS 類別與函式介面使用系統服務，不必直接處理每一個硬體細節。

## 2. Jack OS 的整體架構

Jack OS 由八個主要類別組成：

| 類別 | 主要責任 | 代表性服務 |
|---|---|---|
| `Math` | 數學及位元運算 | `multiply`、`divide`、`sqrt`、`abs`、`min`、`max` |
| `Memory` | 記憶體讀寫與動態配置 | `peek`、`poke`、`alloc`、`deAlloc` |
| `Screen` | 圖形繪製與螢幕控制 | `clearScreen`、`setColor`、`drawPixel`、`drawLine`、`drawRectangle`、`drawCircle` |
| `Output` | 文字輸出與游標管理 | `printChar`、`printString`、`printInt`、`println`、`backSpace` |
| `Keyboard` | 鍵盤輸入 | `keyPressed`、`readChar`、`readLine`、`readInt` |
| `String` | 字串資料型別與操作 | `length`、`charAt`、`appendChar`、`intValue`、`setInt` |
| `Array` | 陣列配置與釋放 | `new`、`dispose` |
| `Sys` | 系統初始化、錯誤及控制 | `init`、`halt`、`wait`、`error` |

整體依賴關係可概括為：`Sys` 負責啟動及協調各模組；`Array` 與 `Memory` 提供底層儲存能力；`Math` 提供數學運算；`Screen`、`Output`、`Keyboard` 提供輸入輸出；`String` 建立在陣列與記憶體服務之上。

## 3. 各模組設計與運作原理

### 3.1 Math：數學函式庫

`Math` 以 Jack 程式實作常用數學功能。初始化函式 `init()` 建立 `powers_of_two` 陣列，預先保存 2 的 0 次方至 15 次方，供位元操作及其他數學函式使用。

- `bit(x, n)`：利用遮罩判斷整數 `x` 的第 `n` 個位元。
- `two_to_the(power)`：查表取得 2 的指定次方。
- `multiply(x, y)`：掃描乘數的 16 個位元；遇到位元為 1 時，將目前左移倍增的被乘數加到總和。
- `divide(x, y)`：使用遞迴方式進行二進位除法，並處理正負號。
- `mod(x, y)`：利用商計算餘數。
- `sqrt(x)`：逐步建立平方根近似值，檢查平方後是否超過輸入值。
- `abs`、`min`、`max`：提供絕對值、最小值及最大值。

這些函式展示如何以基本加減、比較、位元操作及迴圈組合出較高階的數學服務。

### 3.2 Memory：記憶體管理

`Memory` 管理 Hack RAM 中的動態配置區域，並提供直接讀寫記憶體的介面。

主要函式：

- `peek(address)`：讀取指定 RAM 位址的內容。
- `poke(address, value)`：將資料寫入指定 RAM 位址。
- `alloc(size)`：配置指定大小的記憶體區塊並回傳可使用位置。
- `deAlloc(object)`：釋放先前配置的區塊。

此版本使用空閒區塊鏈結串列（free list）管理可用記憶體。空閒區塊的標頭保存區塊大小與下一個空閒區塊的位址；已配置區塊的標頭保存區塊大小。

配置時，`best_fit(size)` 搜尋足以容納需求且大小最合適的空閒區塊；`do_alloc` 負責切分區塊或取用整個區塊，並更新 free list。釋放時，`deAlloc` 將區塊放回空閒串列，並檢查相鄰區塊是否連續，以便合併相鄰的空閒空間，降低記憶體碎片。

依照原始程式，堆積管理區域設定為 RAM 位址 2048 至 16383。`memory` 設為 0，讓 `memory[address]` 可以作為指定 RAM 位址的索引方式。

### 3.3 Array：陣列服務

`Array` 提供簡單的動態陣列介面：

- `Array.new(size)`：呼叫 `Memory.alloc(size)` 配置連續記憶體並回傳基底位址。
- `dispose()`：呼叫 `Memory.deAlloc(this)` 釋放陣列使用的記憶體。

陣列本身不額外保存長度等欄位；使用者程式需要自行管理陣列長度及索引範圍。

### 3.4 Screen：圖形輸出

Hack 螢幕採用記憶體映射方式，螢幕記憶體從 RAM 位址 16384 開始。畫面大小為 512 × 256 像素，每個 16-bit word 對應水平 16 個像素，因此每一列需要 32 個 word，整個螢幕使用 8192 個 word。

像素 `(x, y)` 對應的 word 位址偏移為：

```text
address = y * 32 + x / 16
bit position = x % 16
```

`Screen` 將此記憶體區域視為陣列，透過位元遮罩更新指定像素，而不影響同一個 word 的其他像素。

主要功能：

- `clearScreen()`：清除畫面。
- `setColor(b)`：設定後續繪圖使用的顏色。
- `drawPixel(x, y)`：繪製單一像素。
- `drawLine(x1, y1, x2, y2)`：繪製直線，並針對水平、垂直及斜線處理。
- `drawRectangle(x1, y1, x2, y2)`：繪製實心矩形。
- `drawCircle(cx, cy, r)`：繪製圓形。

### 3.5 Output：文字輸出

`Output` 在圖形螢幕上建立文字顯示功能。它使用字元點陣（character bitmap）描述字形，再將字形資料寫入螢幕記憶體。

主要資料包括：

- `charMaps`：字元對應的點陣資料。
- `charMasks`：更新字元左右位置時使用的遮罩。
- `cursor_x`、`cursor_y`：目前文字游標位置。
- `screen`：螢幕記憶體的基底位址。

主要函式：

- `init()`、`initMap()`：初始化游標與字元點陣表。
- `moveCursor(i, j)`：移動文字游標。
- `printChar(c)`：輸出單一字元。
- `printString(s)`：逐字輸出字串。
- `printInt(i)`：將整數轉成文字後輸出。
- `println()`：移至下一行。
- `scroll()`：處理畫面捲動。
- `backSpace()`：處理退格。

### 3.6 Keyboard：鍵盤輸入

Hack 鍵盤透過 RAM 位址 24576 的記憶體映射暫存器提供目前按鍵的鍵碼。`Keyboard.init()` 將 `keyboard` 指向該位址，`keyPressed()` 讀取目前值。

- `keyPressed()`：立即回傳目前按鍵；沒有按鍵時回傳 0。
- `readChar()`：等待按鍵按下、取得字元，再等待按鍵放開，並將輸入字元回顯。
- `readLine(message)`：顯示提示訊息並讀取一行文字。
- `readInt(message)`：讀取輸入內容並轉換成整數。

`readChar()` 的等待方式是持續輪詢鍵盤狀態，屬於忙碌等待（busy-waiting）。

### 3.7 String：字串處理

`String` 使用底層 `Array` 儲存字元，並以欄位記錄緩衝區容量及目前字串長度。

| 欄位 | 用途 |
|---|---|
| `buffer` | 儲存字元的陣列 |
| `buffer_len` | 緩衝區最大容量 |
| `str_len` | 目前字串長度 |

主要函式包含：

- `new(maxLength)`：建立字串及其緩衝區。
- `dispose()`：釋放字串使用的記憶體。
- `length()`、`charAt(j)`、`setCharAt(j, c)`：取得長度及存取字元。
- `appendChar(c)`、`eraseLastChar()`：新增或刪除最後一個字元。
- `intValue()`、`setInt(number)`：字串與整數之間的轉換。
- `newLine()`、`backSpace()`、`doubleQuote()`：回傳常用控制字元。

### 3.8 Sys：系統控制

`Sys` 提供 Jack OS 的初始化及基本控制功能。`Sys.init()` 依序呼叫 `Math.init()`、`Output.init()`、`Screen.init()`、`Keyboard.init()`、`Memory.init()`，接著執行 `Main.main()`，最後呼叫 `Sys.halt()`。

其他功能：

- `halt()`：以無限迴圈停止後續程式執行。
- `wait(duration)`：以迴圈消耗處理時間，提供約略延遲。
- `error(errorCode)`：輸出錯誤訊息及代碼，然後停止執行。

## 4. Jack OS 的啟動與呼叫流程

```text
硬體 / VM 啟動
      |
      v
  Sys.init()
      |
      +--> Math.init()
      |
      +--> Output.init()
      |
      +--> Screen.init()
      |
      +--> Keyboard.init()
      |
      +--> Memory.init()
      |
      v
  Main.main()
      |
      v
  Sys.halt()
```

各模組透過 Jack 類別與函式介面彼此呼叫。使用者程式可以直接使用 `Math.multiply()`、`Output.printString()`、`Keyboard.readInt()`、`Array.new()` 等服務，而不必自行處理底層記憶體位址與硬體細節。

## 5. 作業系統的設計重點

1. **模組化**：將數學、記憶體、圖形、文字、鍵盤、字串、陣列及系統控制分成不同類別，讓每個模組負責明確的工作。
2. **抽象化**：使用者程式透過 OS API 呼叫服務，不必直接操作硬體暫存器或螢幕記憶體。
3. **分層依賴**：`Array` 使用 `Memory`；`String` 使用 `Array`；`Output` 使用字串及螢幕服務；其他應用程式再呼叫這些較高階服務。
4. **以軟體實作功能**：例如 `Math` 以基本運算實作乘除法，`Screen` 以記憶體與位元操作繪圖，`Keyboard` 以輪詢讀取鍵盤狀態。
5. **資源管理**：透過 `Memory.alloc` 與 `Memory.deAlloc` 管理動態記憶體，讓陣列與字串等物件可以配置及釋放空間。

## 6. 原始碼與測試資料

本次參考的第 12 章資料位於：

```text
nand2tetris/12/
├── Array.jack
├── Keyboard.jack
├── Math.jack
├── Memory.jack
├── Output.jack
├── Screen.jack
├── String.jack
├── Sys.jack
├── ArrayTest/
├── KeyboardTest/
├── MathTest/
├── MemoryTest/
├── OutputTest/
├── ScreenTest/
├── StringTest/
└── SysTest/
```

各測試資料夾提供對應的 Jack 測試程式、VM 程式，以及部分 `.tst`、`.cmp` 測試腳本或輸出範例。這些資料可用來觀察 OS API 的預期行為及測試結果。

## 7. 測試方式

本章重點是閱讀、理解及說明 Jack OS 的實作。若要進一步執行測試，可使用 nand2tetris 工具：

1. 使用 Jack Compiler 將 OS 類別與測試程式編譯成 VM 程式。
2. 將相關 VM 檔案放在同一個測試目錄，確保測試需要的 OS 模組皆可用。
3. 使用 VM Emulator 或依測試資料提供的 `.tst` 腳本執行。
4. 對照 `.cmp` 比對檔或範例輸出，確認結果是否符合預期。

本 README 依據提供的教材及原始碼整理設計與運作原理；不將檔案存在或測試資料提供，直接視為已完成實際執行測試。

## 8. 學習心得

透過 Chapter 12，可以了解作業系統不只是提供一組函式，而是透過模組化的服務介面，將硬體資源與應用程式隔離。Jack OS 使用 Jack 語言實作記憶體管理、數學函式、螢幕繪圖、文字輸出及鍵盤輸入等功能，讓上層程式能以較簡單的方式使用底層資源。

本章也串連前面章節的成果：Jack 程式可經由 Jack Compiler 轉換成 VM 指令，再由 VM Translator 轉換成 Hack Assembly，最後在 Hack 平台上執行。透過這個流程，可以理解從高階語言、虛擬機器到硬體抽象層的完整軟體階層。

## 9. 參考資料

- 課堂教材：`lecture 12.pdf`，From Nand to Tetris — Chapter 12: Operating System。
- 課程原始碼與測試資料：<https://github.com/ccc115a/co/tree/main/nand2tetris/12>
- nand2tetris 官方網站：<https://www.nand2tetris.org/>
- nand2tetris Project 12：<https://www.nand2tetris.org/project12>
