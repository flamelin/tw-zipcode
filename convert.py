import json

import xlrd

# 縣市名稱清單（長的優先比對，避免「嘉義」誤配）
CITIES = [
    "臺北市", "基隆市", "新北市", "宜蘭縣", "新竹市", "新竹縣",
    "桃園市", "苗栗縣", "臺中市", "彰化縣", "南投縣",
    "嘉義市", "嘉義縣", "雲林縣",
    "臺南市", "高雄市", "澎湖縣", "屏東縣",
    "臺東縣", "花蓮縣", "金門縣", "連江縣",
]


def split_city_district(full_name: str) -> tuple[str, str]:
    """從合併名稱中拆分縣市與鄉鎮區。"""
    for city in CITIES:
        if full_name.startswith(city):
            district = full_name[len(city):]
            return city, district if district else city
    # 釣魚台歸入宜蘭縣
    if "釣魚" in full_name:
        return "宜蘭縣", full_name
    return full_name, full_name


def convert(xls_path: str = "county_h_10706.xls", json_path: str = "tw-zipcode.json"):
    wb = xlrd.open_workbook(xls_path)
    sh = wb.sheet_by_index(0)

    city_map = {}

    for row in range(sh.nrows):
        zip_val = str(sh.cell_value(row, 0)).strip()
        full_name = str(sh.cell_value(row, 1)).strip()

        if not zip_val or not full_name:
            continue

        city, district = split_city_district(full_name)

        if city not in city_map:
            city_map[city] = []

        city_map[city].append({"zip": zip_val, "name": district})

    results = [
        {"city": city, "districts": districts}
        for city, districts in city_map.items()
    ]

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    total = sum(len(c["districts"]) for c in results)
    print(f"完成！共 {len(results)} 個縣市、{total} 個鄉鎮市區，已寫入 {json_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="將中華郵政「縣市鄉鎮中英對照 Excel 檔」轉換為 JSON")
    parser.add_argument("xls_path", help="輸入的 XLS 檔案路徑")
    parser.add_argument("-o", "--output", default="tw-zipcode.json", help="輸出的 JSON 檔案路徑 (預設: tw-zipcode.json)")
    args = parser.parse_args()

    convert(xls_path=args.xls_path, json_path=args.output)
