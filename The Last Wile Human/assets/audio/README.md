# The Last Wile Human 오디오 에셋

외부 음원이나 샘플을 사용하지 않고 `tools/generate_audio_assets.py`에서 직접 합성한 프로젝트용 원본 오디오입니다.

| 파일 | 용도 | 길이 | 형식 | 특징 |
|---|---|---:|---|---|
| `lobby_dark_horizon.wav` | 로비 배경음 | 53.333초 | 44.1 kHz, 16-bit, stereo | 72 BPM, D minor, 낮은 드론과 희미한 종소리, 어두운 폐허와 노을 분위기, 심리스 루프 |
| `gameplay_whispering_wilds.wav` | 인게임 배경음 | 68.571초 | 44.1 kHz, 16-bit, stereo | 56 BPM, 잔잔한 다크 앰비언트, 바람과 멀리 있는 새소리, 심리스 루프 |
| `ui_click.wav` | UI 버튼 클릭 | 0.115초 | 44.1 kHz, 16-bit, mono | 짧고 부드러운 목재·금속 계열 원샷 |

권장 시작 음량은 로비 음악 `0.55`, 인게임 음악 `0.35`, UI 클릭 `0.70`입니다. 실제 적용 시 배경음 두 파일은 반복 재생하고 `ui_click.wav`는 한 번만 재생합니다.

재생성:

```powershell
python "The Last Wile Human\tools\generate_audio_assets.py"
```
