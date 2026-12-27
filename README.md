# SakuraSCPI

Sakura Editor のマクロから、エディタ内の SCPI スクリプトをクリップボード経由で読み込み、TCP ソケットで機器へ送信するツールです。クエリコマンドを送信した場合は、機器からの応答をコンソールに表示します。

### 入力例
```text
*IDN?
SYST:ERR?
```

### 出力例
```text
<< *IDN?
>> TestServer,SCPI-TestDevice,123456,1.0
<< SYST:ERR?
>> 0,"No error"
================================================================
Lines: 2
```

## 主な機能

- SCPIコマンド送信
- 測定器からの応答取得
- TCP/IP通信
- Raw Socket通信
- HiSLIP通信（対応予定）
- 通信タイムアウト処理
- 通信ログ出力

## 対応通信方式

| 通信方式 | 対応状況 |
|---|---|
| TCP/IP Raw Socket | 対応 |
| HiSLIP | 対応予定 |

## 必要な環境

- Windows
- Python 3
- Sakura Editor（付属の `SakuraSCPI.js` をマクロとして実行する）

外部 Python パッケージは使用していません。

## 使い方

1. `config.json` の接続先を設定します。
2. Sakura Editor で SCPI スクリプトを開きます。
3. `SakuraSCPI.js` を Sakura Editor のマクロとして実行します。マクロが編集中のテキストをクリップボードにコピーし、１行ずつSCPIコマンドをサーバーに送信します。

実行後はPowershellが起動し、レスポンスを表示します。

## 接続設定

`config.json` の例です。

```json
{
  "connection": "socket",
  "socket": {
    "host": "127.0.0.1",
    "port": 10001,
    "timeout": 2,
    "response_buffer_size": 1024
  },
  "placeholder": {}
}
```

- `host` / `port`: 接続する機器のアドレスとポート
- `timeout`: ソケット接続時のタイムアウト（秒）
- `response_buffer_size`: クエリ応答の受信バッファサイズ（バイト）

## スクリプトの書式

- 1 行に 1 つ以上の SCPI コマンドを記述します。
- `;` で連結したコマンドは個別に送信されます。
- `#` で始まる行と空行は無視されます。
- `@` で始まる行はディレクティブとして扱われ、SCPI コマンドとしては送信されません。
- SCPI コマンドは改行を付けて送信されます。末尾が `?` のコマンドでは応答を受信して表示します。

### 接続先の上書き

スクリプトの先頭行に `@SOCK` と JSON オブジェクトを記述すると、そのスクリプト実行中の接続設定を上書きできます。
`config.json`の編集を省略できます。

```text
@SOCK {"host": "192.168.1.10", "port": 5025}
*IDN?
```

### プレースホルダー

`@PLACEHOLDER(<名前>, 値)` で定義した値は、その行以降にある同じ `<名前>` を置き換えます。名前には英字または `_` で始まる英数字と `_` を使用できます。

```text
@PLACEHOLDER(<channel>, 1)
MEAS:VOLT<channel>?
```

### 空行の出力

`@BLANK` はコンソール出力に空行を挿入します。

### テンプレート
```text
@SOCK { "host": "192.168.0.2", "port": 5025 }
# @SOCK の後に接続先サーバーのホスト名とポート番号を指定可能。
# マクロファイルと同じフォルダにあるconfig.jsonを編集することで
# この記述は省略可能。

# ";"の連結に対応。
# 接続サーバーが非対応であってもマクロで分割するため使用可能
*IDN?;*OPC?;*ESR?;*STB?

# @PLACEHOLDER(置換対象文字, 置換後文字)　・・・　プレースホルダーの定義。
# 以下の例だと、この行以降の<m>は1に置き換えて送信される。
@PLACEHOLDER(<m>, 1)
@PLACEHOLDER(<d>, 1)

# @BLANK　・・・　出力結果に改行を入れる
@BLANK
MEAS<m>:VOLT<d> 0.3452
MEAS<m>:VOLT<d>?

@PLACEHOLDER(<m>, 5)
@PLACEHOLDER(<d>, 2)
MEAS<m>:VOLT<d> 0.3452
MEAS<m>:VOLT<d>?
MEAS:CURR?
MEAS:POW?
MEAS:TEMP?

CONF:VOLT:DC
MEAS:VOLT?
*CLS
SYST:ERR?
```

## ライセンス

このプロジェクトは [MIT License](LICENSE) のもとで公開されています。
