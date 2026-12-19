ARIA wake-word models (openWakeWord .onnx). Used only as a fallback: ARIA's default
wake-word engine is Vosk keyword spotting ("hey aria" / "hey arya" ...), see core/config.py.

hey_aria.onnx     - community model from https://github.com/jojasadventure/hey-aria
                    (MIT License, (c) jojasadventure). Used under the MIT License.

To use one instead of Vosk, set WAKE_WORD_ENGINE = "openwakeword" in core/config.py.
