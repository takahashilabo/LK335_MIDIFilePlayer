# LK335 Python MIDI プレーヤー

PythonでカシオトーンLK335にMIDIファイルを再生し、鍵盤を光らせながら演奏するプログラムです。

## 機能

- MIDIファイル（`.mid`）の読み込みと再生
- 再生に合わせて鍵盤を自動的に点灯・消灯
- 再生速度の調整（練習用にゆっくり再生可能）
- LK335の自動検出とMIDIポート接続
- チャンネル3で鍵盤LED制御、チャンネル4で音声出力

## LK335の仕様

LK335は以下のMIDIチャンネル構成で動作します：

- **チャンネル3**: 鍵盤LED点灯/消灯制御専用（音は鳴らない）
- **チャンネル4**: 音声出力専用
- 音色設定: バンク2、プログラム0

## セットアップ

### 1. 環境構築

```bash
uv sync
```

### 2. MIDI接続確認

LK335をUSBケーブルで接続し、以下を実行してポートを確認:

```bash
uv run src/main.py
```

## 使用方法

### MIDIファイルの再生

```bash
uv run src/main.py
```

デフォルトでは`src/summer.mid`を再生します。

### 再生速度の変更

`src/main.py`の185行目を編集して速度を調整できます：

```python
play_midi_file(output, "src/summer.mid", tempo_scale=0.7)
```

- `tempo_scale=1.0`: 通常速度（デフォルト）
- `tempo_scale=0.5`: 半分の速度（ゆっくり練習用）
- `tempo_scale=0.7`: 70%の速度
- `tempo_scale=2.0`: 2倍速

### 別のMIDIファイルを再生

MIDIファイルを`src/`ディレクトリに配置し、ファイル名を変更：

```python
play_midi_file(output, "src/your_song.mid", tempo_scale=1.0)
```

## プログラムの構成

### 主要な関数

#### `play_midi_file(output, filepath, tempo_scale=1.0)`
MIDIファイルを読み込んで再生します。
- `output`: MIDI出力ポート
- `filepath`: MIDIファイルのパス
- `tempo_scale`: 再生速度の倍率

#### `all_notes_off(output)`
チャンネル3と4に対してオールノートオフ信号（CC#123）を送信し、すべての音を停止します。

#### `control_led(output, note, light_up=True)`
個別の鍵盤を制御します。
- `note`: MIDIノート番号（0-127）
- `light_up`: True=点灯、False=消灯

## MIDIノート番号について

| 音名 | ノート番号 | 説明 |
|------|-----------|------|
| C4   | 60        | ミドルC (ド) |
| D4   | 62        | レ |
| E4   | 64        | ミ |
| F4   | 65        | ファ |
| G4   | 67        | ソ |
| A4   | 69        | ラ |
| B4   | 71        | シ |
| C5   | 72        | 高いド |

## 依存パッケージ

- **mido**: MIDI I/O用ライブラリ
- **python-rtmidi**: リアルタイムMIDI入出力

## トラブルシューティング

### ポートが見つからない場合

1. LK335がUSBで正しく接続されているか確認
2. macOS: Audio MIDI設定でLK335が認識されているか確認
3. プログラムを実行すると利用可能なMIDIポート一覧が表示されます

### 音が鳴らない、または鍵盤が光らない

- チャンネル3（LED制御）とチャンネル4（音声）が正しく設定されているか確認
- オールノートオフ機能で残響音をクリア
- LK335の電源を入れ直して再試行

## カスタマイズ例

### コードから直接使用

```python
import mido
from main import play_midi_file, all_notes_off

# MIDI出力ポートを開く
output = mido.open_output("CASIO USB-MIDI")

# オールノートオフ
all_notes_off(output)

# MIDIファイルを再生（通常速度）
play_midi_file(output, "src/summer.mid", tempo_scale=1.0)

# ゆっくり再生（70%速度）
play_midi_file(output, "src/summer.mid", tempo_scale=0.7)

output.close()
```

### 個別の鍵盤制御

```python
import mido
from main import control_led

output = mido.open_output("CASIO USB-MIDI")

# C4（ド）を点灯
control_led(output, note=60, light_up=True)

# 1秒待機
import time
time.sleep(1)

# C4を消灯
control_led(output, note=60, light_up=False)

output.close()
```

## 技術詳細

### MIDIチャンネル構成
- **チャンネル3（channel=2）**: LED制御専用。ノートオン/オフで鍵盤を点灯/消灯
- **チャンネル4（channel=3）**: 音声出力。実際の音を再生

### テンポ制御
`tempo_scale`パラメータは、MIDIメッセージ間の待機時間を調整します：
```python
time.sleep(msg.time / tempo_scale)
```
値が小さいほど遅く、大きいほど速く再生されます。

## ライセンス

MIT License
