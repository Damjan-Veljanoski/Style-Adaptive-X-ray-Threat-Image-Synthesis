# Detector settings (identical for A-D)

| detector setting    | value                                          |
|:--------------------|:-----------------------------------------------|
| model               | YOLO26s (COCO-pretrained), Ultralytics 8.4.175 |
| image size          | 640                                            |
| epochs / batch      | 50 / 16                                        |
| seed                | 0 (deterministic)                              |
| early stopping      | none (patience 100)                            |
| checkpoint          | best validation mAP50-95                       |
| colour augmentation | hsv_h 0, hsv_s 0.3, hsv_v 0.4                  |
| JPEG augmentation   | quality 60-95, p 0.5, all training images      |
| training data A     | 11,650 real                                    |
| training data B/C/D | 11,650 real + 3,000 synthetic                  |
