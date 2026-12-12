# Models

`render_premium.py` uses MediaPipe's selfie segmenter to cut the speaker out for `layout` events (cards behind the speaker).
Download `selfie_multiclass_256x256.tflite` from the MediaPipe Image Segmenter model page, save it here as `selfie_multiclass.tflite` (git-ignored), or change `paths.segmenter_model` in your config. Videos without `layout` events do not need it.
