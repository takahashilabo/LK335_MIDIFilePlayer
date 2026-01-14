"""
カシオトーン LK335 MIDI制御プログラム
USB経由で鍵盤を光らせたり音を再生したりします
"""

import mido
import time
from typing import List, Tuple


def list_midi_ports() -> Tuple[List[str], List[str]]:
    """利用可能なMIDI入出力ポートを表示"""
    outputs = mido.get_output_names()
    inputs = mido.get_input_names()
    
    print("利用可能なMIDI出力ポート:")
    for i, port in enumerate(outputs):
        print(f"  {i}: {port}")
    
    print("\n利用可能なMIDI入力ポート:")
    for i, port in enumerate(inputs):
        print(f"  {i}: {port}")
    
    return outputs, inputs


def find_lk335_port() -> str:
    """LK335のMIDIポートを自動検出"""
    outputs = mido.get_output_names()
    
    # LK335またはカシオ関連のポート名を探す
    for port in outputs:
        if "Casio" in port or "LK335" in port or "LK-335" in port:
            return port
    
    # 見つからない場合、最初のポートを返す
    if outputs:
        return outputs[0]
    
    raise RuntimeError("MIDI出力ポートが見つかりません")


def all_notes_off(output: mido.MidiFile):
    """チャンネル3と4にオールノートオフ信号を送信
    
    Args:
        output: MIDOの出力ポート
    """
    print("オールノートオフを送信中...")
    # チャンネル3 (channel=2) にオールノートオフ (CC#123)
    all_off_ch3 = mido.Message("control_change", control=123, value=0, channel=2)
    output.send(all_off_ch3)
    
    # チャンネル4 (channel=3) にオールノートオフ (CC#123)
    all_off_ch4 = mido.Message("control_change", control=123, value=0, channel=3)
    output.send(all_off_ch4)
    
    print("オールノートオフ完了\n")


def control_led(output: mido.MidiFile, note: int, light_up: bool = True):
    """LK335の鍵盤を光らせる
    
    Args:
        output: MIDOの出力ポート
        note: MIDIノート番号 (0-127)
        light_up: Trueで光らせる、Falseで消す
    """
    status = "点灯" if light_up else "消灯"
    
    # 鍵盤を光らせる: チャンネル3 (channel=2) にノートオン/オフ
    if light_up:
        msg_led = mido.Message("note_on", note=note, velocity=127, channel=2)
    else:
        msg_led = mido.Message("note_off", note=note, velocity=0, channel=2)
    output.send(msg_led)
    
    # 音を鳴らす: チャンネル4 (channel=3) にノートオン/オフ
    if light_up:
        msg_sound = mido.Message("note_on", note=note, velocity=127, channel=3)
    else:
        msg_sound = mido.Message("note_off", note=note, velocity=0, channel=3)
    output.send(msg_sound)
    
    print(f"ノート {note} を{status}")


def play_midi_file(output: mido.MidiFile, filepath: str, tempo_scale: float = 1.0):
    """MIDIファイルを読み込んで再生
    
    Args:
        output: MIDOの出力ポート
        filepath: MIDIファイルのパス
        tempo_scale: 再生速度の倍率 (1.0=通常, 0.5=半分の速度, 2.0=2倍速)
    """
    print(f"MIDIファイルを読み込み中: {filepath}")
    mid = mido.MidiFile(filepath)
    print(f"テンポ: {mid.ticks_per_beat} ticks/beat")
    print(f"トラック数: {len(mid.tracks)}")
    print(f"総演奏時間: {mid.length:.2f}秒")
    print(f"再生速度: {tempo_scale}x\n")
    
    print("MIDIファイルを再生中...")
    
    # MIDIファイル内の全メッセージを時間順に処理（手動タイミング制御）
    for msg in mid:
        # メッセージ間の待機時間を調整
        if msg.time > 0:
            time.sleep(msg.time / tempo_scale)
        
        # ノートオン/オフメッセージの場合、チャネル3とチャネル4に送信
        if msg.type in ['note_on', 'note_off']:
            # 元のメッセージがノートオンで、velocityが0の場合はノートオフとして扱う
            is_note_on = msg.type == 'note_on' and msg.velocity > 0
            
            if is_note_on:
                # チャネル3でLED点灯
                led_msg = mido.Message('note_on', note=msg.note, velocity=127, channel=2)
                output.send(led_msg)
                # チャネル4で音を鳴らす
                sound_msg = mido.Message('note_on', note=msg.note, velocity=msg.velocity, channel=3)
                output.send(sound_msg)
            else:
                # チャネル3でLED消灯
                led_msg = mido.Message('note_off', note=msg.note, velocity=0, channel=2)
                output.send(led_msg)
                # チャネル4で音を止める
                sound_msg = mido.Message('note_off', note=msg.note, velocity=0, channel=3)
                output.send(sound_msg)
        else:
            # その他のメッセージ（コントロールチェンジ、プログラムチェンジなど）
            # チャネル4に送信（音色制御用）
            if hasattr(msg, 'channel'):
                # チャネルを4に変更して送信
                modified_msg = msg.copy(channel=3)
                output.send(modified_msg)
            else:
                # チャネル情報がないメッセージ（メタメッセージなど）はスキップ
                pass
    
    print("\nMIDIファイル再生完了")


def main():
    """メイン処理"""
    try:
        # MIDI出力ポートを検出
        print("利用可能なMIDIポート:\n")
        list_midi_ports()
        
        print("\nLK335を検出中...\n")
        port_name = find_lk335_port()
        print(f"接続ポート: {port_name}\n")
        
        # MIDI出力ポートを開く
        output = mido.open_output(port_name)
        print(f"ポート型: {type(output)}")
        print(f"ポート情報: {output}\n")
        
        try:
            # チャンネル4の音色設定: バンク2のプログラムチェンジ0
            print("チャンネル4の音色を設定中...")
            # バンクセレクト (CC#0 = MSB, CC#32 = LSB)
            bank_msb = mido.Message("control_change", control=0, value=0, channel=3)
            bank_lsb = mido.Message("control_change", control=32, value=2, channel=3)
            program_change = mido.Message("program_change", program=0, channel=3)
            output.send(bank_msb)
            output.send(bank_lsb)
            output.send(program_change)
            print("音色設定完了: バンク2, プログラム0\n")
            
            # オールノートオフを送信
            all_notes_off(output)
            
            # MIDIファイルを再生
            print("=" * 40)
            print("MIDIファイル再生 (summer.mid)")
            print("=" * 40)
            play_midi_file(output, "../../score/summer.mid", tempo_scale=0.7)  # tempo_scaleで速度調整可能
            
            print("\n処理完了！")
            
        finally:
            # ポートを閉じる
            output.close()
    
    except RuntimeError as e:
        print(f"エラー: {e}")
        print("\nMIDI設定を確認してください:")
        list_midi_ports()


if __name__ == "__main__":
    main()
