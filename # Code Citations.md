# Code Citations

## License: unknown
https://github.com/dongb5/Retinex/blob/e283325c0a3c6ce12607aa67ad68082bf5327608/retinex.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: MIT
https://github.com/atomicoo/EnhanceIMG/blob/8c009fbb6c5461ff6d7f30bdacec72232639c7f2/awegan/datasets/degraded_dataset.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: unknown
https://github.com/Fanynwork/image_defogging/blob/4ef37ff1099c83507e1a28feaff028b20ad5ef79/model.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: unknown
https://github.com/dongb5/Retinex/blob/e283325c0a3c6ce12607aa67ad68082bf5327608/retinex.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:
```


## License: MIT
https://github.com/atomicoo/EnhanceIMG/blob/8c009fbb6c5461ff6d7f30bdacec72232639c7f2/awegan/datasets/degraded_dataset.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:
```


## License: unknown
https://github.com/Fanynwork/image_defogging/blob/4ef37ff1099c83507e1a28feaff028b20ad5ef79/model.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:
```


## License: unknown
https://github.com/dongb5/Retinex/blob/e283325c0a3c6ce12607aa67ad68082bf5327608/retinex.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: MIT
https://github.com/atomicoo/EnhanceIMG/blob/8c009fbb6c5461ff6d7f30bdacec72232639c7f2/awegan/datasets/degraded_dataset.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: unknown
https://github.com/Fanynwork/image_defogging/blob/4ef37ff1099c83507e1a28feaff028b20ad5ef79/model.py

```
"
    total = img.shape[0] * img.shape[1]
    for i in range(img.shape[2]):
        unique, counts = np.unique(img[:, :, i], return_counts=True)
        current = 0
        for u, c in zip(unique, counts):
            if float(current) / total < low_clip:
                low_val = u
            if float(current) / total < high_clip:
                high_val = u
            current += c
        img[:, :, i] = np.clip(img[:, :, i], low_val
```


## License: unknown
https://github.com/cormacguerin/lepton/blob/620f81af07c3f4ef194e7d8a5c2f6a6ce826e035/flask/utils.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] /
```


## License: GPL-3.0
https://github.com/robocomp/robocomp-robolab/blob/686d04e8ae6fb4f6cdf96151fb8ad4c121352c8b/components/detection/colorTraking/src/specificworker.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] /
```


## License: GPL-3.0
https://github.com/robocomp/robocomp-robolab/blob/686d04e8ae6fb4f6cdf96151fb8ad4c121352c8b/components/detection/colorTraking/src/specificworker.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    
    result
```


## License: unknown
https://github.com/cormacguerin/lepton/blob/620f81af07c3f4ef194e7d8a5c2f6a6ce826e035/flask/utils.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    
    result
```


## License: GPL-3.0
https://github.com/robocomp/robocomp-robolab/blob/686d04e8ae6fb4f6cdf96151fb8ad4c121352c8b/components/detection/colorTraking/src/specificworker.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    
    result = cv2.cvtColor(result, cv2.COLOR_LAB2BGR
```


## License: unknown
https://github.com/cormacguerin/lepton/blob/620f81af07c3f4ef194e7d8a5c2f6a6ce826e035/flask/utils.py

```
.cvtColor(img, cv2.COLOR_BGR2LAB)
    avg_a = np.average(result[:, :, 1])
    avg_b = np.average(result[:, :, 2])
    
    result[:, :, 1] = result[:, :, 1] - ((avg_a - 128) * (result[:, :, 0] / 255.0) * 1.1)
    result[:, :, 2] = result[:, :, 2] - ((avg_b - 128) * (result[:, :, 0] / 255.0) * 1.1)
    
    result = cv2.cvtColor(result, cv2.COLOR_LAB2BGR
```

