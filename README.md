# midi2buzzer

把 MIDI 文件转换成蜂鸣器播放代码，支持 K230 的 `YbBuzzer`、Arduino 和 ESP32。

## 用户使用

安装 Python 依赖：

```bash
python -m pip install -r requirements.txt
```

列出 MIDI 轨道（`--target` 为必选参数）：

```bash
python main.py song.mid --target k230 --list-tracks
```

转换 MIDI，按目标平台生成对应文件：

```bash
python main.py song.mid --target k230
python main.py song.mid --target arduino
python main.py song.mid --target esp32
```

默认输出扩展名为 K230 `.py`、Arduino `.h`、ESP32 `.ino`。Arduino 和 ESP32 可用 `--format h` 或 `--format ino` 选择输出格式；头文件提供 `playMusic()` 函数，草图在 `setup()` 中播放。蜂鸣器默认连接引脚 8，可在生成文件中修改。

```bash
python main.py song.mid --target arduino --format ino
```

指定轨道或自定义输出路径：

```bash
python main.py song.mid --target k230 --track 1 --out song_buzzer.py
```

不指定 `--track` 时会自动选择轨道；`--out` 可选，用于覆盖默认输出路径。还可以用 `--transpose -12` 移调一个八度、用 `--quantize 8` 调整量化精度，或用 `--min-ms 50` 设置最短音符时长。运行 `python main.py --help` 查看全部参数。

K230 生成的文件需要在带有 `ybUtils.YbBuzzer` 的环境中运行；Arduino/ESP32 `.ino` 文件可用 Arduino IDE 或 Arduino CLI 编译上传，`.h` 文件需由项目草图包含并调用 `playMusic()`。

## 代码贡献者

- `main.py` 负责命令行参数和转换流程编排。
- `core/parser.py` 负责从 MIDI 轨道提取音符并选择轨道。
- `core/timeline.py` 负责节拍换算、音符量化和播放序列生成。
- `backends/` 存放各目标平台的代码生成器；每个 backend 通过 `render()` 生成目标代码。

新增目标平台时，尽量将平台专属输出逻辑放入对应 backend，避免耦合到核心 MIDI 处理。提交前可运行 `python -m compileall -q main.py core backends` 检查语法，并用 `python main.py --help` 验证 CLI。
