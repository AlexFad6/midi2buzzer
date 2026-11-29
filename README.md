# midi2buzzer

把 MIDI 文件转换成蜂鸣器播放的 Python 代码。目前生成的目标代码适用于 K230 的 `YbBuzzer`。

## 用户使用

安装 Python 依赖：

```bash
python -m pip install -r requirements.txt
```

列出 MIDI 轨道：

```bash
python main.py song.mid --list-tracks
```

转换 MIDI，默认在输入文件旁生成同名 `.py` 文件：

```bash
python main.py song.mid
```

指定轨道或自定义输出路径：

```bash
python main.py song.mid --track 1 --out song_buzzer.py
```

不指定 `--track` 时会自动选择轨道；`--out` 可选，用于覆盖默认输出路径。还可以用 `--transpose -12` 移调一个八度、用 `--quantize 8` 调整量化精度，或用 `--min-ms 50` 设置最短音符时长。运行 `python main.py --help` 查看全部参数。

生成的文件需要在带有 `ybUtils.YbBuzzer` 的 K230 环境中运行。

## 代码贡献者

- `main.py` 负责命令行参数和转换流程编排。
- `core/parser.py` 负责从 MIDI 轨道提取音符并选择轨道。
- `core/timeline.py` 负责节拍换算、音符量化和播放序列生成。
- `backends/` 存放各目标平台的代码生成器；`backends/k230.py` 实现 K230 输出。

新增目标平台时，尽量将平台专属输出逻辑放入对应 backend，避免耦合到核心 MIDI 处理。提交前可运行 `python -m compileall -q main.py core backends` 检查语法，并用 `python main.py --help` 验证 CLI。
