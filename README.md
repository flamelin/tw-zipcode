# tw-zipcode

將中華郵政「縣市鄉鎮中英對照 Excel 檔」轉換為台灣郵遞區號的 JSON 格式。
並補上離島判定欄位 `is_island`，方便程式判斷。
本專案已附上轉換完成的 [tw-zipcode.json](tw-zipcode.json)（資料來源為 112/09/19 版本），可直接取用。

## 資料來源

1. 前往[中華郵政全球資訊網 - 下載專區](https://www.post.gov.tw/post/internet/Download/all_list.jsp?ID=2201)
2. 下載 **6.1 縣市鄉鎮中英對照 Excel 檔（漢語拼音）**

## 自行轉換

### 安裝依賴

```bash
pip install xlrd
```

### 執行轉換

```bash
python convert.py <XLS 檔案路徑>
```

例如：

```bash
python convert.py county_h_10706.xls
python convert.py county_h_10706.xls -o output.json  # 自訂輸出檔名，預設為 tw-zipcode.json
```

## 輸出格式

```json
[
  {
    "city": "臺北市",
    "city_en": "Taipei City",
    "districts": [
      { "zip": "100", "name": "中正區", "name_en": "Zhongzheng Dist.", "is_island": false },
      { "zip": "103", "name": "大同區", "name_en": "Datong Dist.", "is_island": false }
    ]
  },
  {
    "city": "澎湖縣",
    "city_en": "Penghu County",
    "districts": [
      { "zip": "880", "name": "馬公市", "name_en": "Magong City", "is_island": true }
    ]
  }
]
```

### 離島判定（`is_island`）

依《[離島建設條例](https://law.moj.gov.tw/)》第 2 條「與臺灣本島隔離屬我國管轄之島嶼」。
