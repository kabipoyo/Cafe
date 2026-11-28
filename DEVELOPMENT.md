# MusicBot 開発者向けガイド

## Windowsでの環境構築

Python 3.13を用意し、このフォルダで依存関係をインストールします。

```powershell
python -m pip install -r requirements.txt
```

初回は `.env.example` を `.env` にコピーし、Discord Botのトークンを `TOKEN` に設定します。

Discord Developer Portal の **Bot** 設定で **Message Content Intent** と **Server Members Intent** を有効にします。Botにテキストチャンネルの閲覧・送信と、ボイスチャンネルの接続・発言を許可します。

## FFmpegと音源

下表のパスにFFmpegと音源を用意します。別の場所にある場合は、該当するファイルのパス設定を変更します。

| 用途 | 現在のパス | 設定箇所 |
| --- | --- | --- |
| FFmpeg（各再生コマンド共通） | `ffmpeg-master-latest-win64-gpl-shared/bin/ffmpeg.exe` | `bgm.py`、`single_audio.py`、`random_audio.py` |
| `%cafe` | `C:/Users/washi/Music/サウンドトラック/The Sound of Kirby Café 2/` 内の `.mp3` | `bgm.py` |
| `%play` | `C:/Users/washi/Videos/バチコン/salmon_run_grill.mp3` | `single_audio.py` |
| `%randomstart` | `exercise/` 内の音源 | `random_audio.py` |

相対パスはこのフォルダが起点です。ランダム再生コマンドを使う場合は、起動前に `exercise/` を作成して音源を入れます。フォルダがないと起動時にランダム再生コマンドの読み込みに失敗します。

## 起動

```powershell
python discordbot.py
```

起動後はDiscordで `%ping` を送信し、`pong` が返ることを確認します。
