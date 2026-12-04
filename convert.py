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

# 離島（依《離島建設條例》第 2 條：與臺灣本島隔離屬我國管轄之島嶼）
# 實務適用範圍見同條例第 10 條及教育部《離島地區…辦法》：
# 澎湖縣、金門縣（含烏坵鄉）、連江縣、臺東縣綠島鄉、蘭嶼鄉、屏東縣琉球鄉
ISLAND_CITIES = {"澎湖縣", "金門縣", "連江縣"}
ISLAND_DISTRICTS = {
    ("屏東縣", "琉球鄉"),
    ("臺東縣", "綠島鄉"),
    ("臺東縣", "蘭嶼鄉"),
    # 以下無常住人口，但同樣符合第 2 條定義
    ("高雄市", "東沙群島"),
    ("高雄市", "南沙群島"),
}


def is_island(city: str, district: str) -> bool:
    # 釣魚台在不同資料中寫作「釣魚台／釣魚臺／釣魚臺列嶼」，比照 split_city_district 以「釣魚」比對
    return (
        city in ISLAND_CITIES
        or (city, district) in ISLAND_DISTRICTS
        or "釣魚" in district
    )


def cell_text(value) -> str:
    """將 Excel 儲存格內容轉成乾淨字串，避免數字欄位變成 100.0。"""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value).strip()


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


def split_english_name(full_name_en: str) -> tuple[str, str]:
    """從英文合併名稱中拆分鄉鎮區英文與縣市英文。"""
    if "," not in full_name_en:
        return full_name_en, ""

    district_en, city_en = full_name_en.rsplit(",", 1)
    return district_en.strip(), city_en.strip()


def convert(xls_path: str = "county_h_10706.xls", json_path: str = "tw-zipcode.json"):
    wb = xlrd.open_workbook(xls_path)
    sh = wb.sheet_by_index(0)

    if sh.ncols < 3:
        raise ValueError("XLS 檔案至少需要郵遞區號、中文名稱、英文名稱三欄")

    city_map = {}

    for row in range(sh.nrows):
        zip_val = cell_text(sh.cell_value(row, 0))
        full_name = cell_text(sh.cell_value(row, 1))
        full_name_en = cell_text(sh.cell_value(row, 2))

        if not zip_val or not full_name:
            continue

        city, district = split_city_district(full_name)
        district_en, city_en = split_english_name(full_name_en)

        if city not in city_map:
            city_map[city] = {"city_en": city_en, "districts": []}
        elif city_en and not city_map[city]["city_en"]:
            city_map[city]["city_en"] = city_en

        city_map[city]["districts"].append({
            "zip": zip_val,
            "name": district,
            "name_en": district_en,
            "is_island": is_island(city, district),
        })

    results = [
        {"city": city, "city_en": data["city_en"], "districts": data["districts"]}
        for city, data in city_map.items()
    ]

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    total = sum(len(c["districts"]) for c in results)
    islands = sum(d["is_island"] for c in results for d in c["districts"])
    print(f"完成！共 {len(results)} 個縣市、{total} 個鄉鎮市區（離島 {islands} 個），已寫入 {json_path}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="將中華郵政「縣市鄉鎮中英對照 Excel 檔」轉換為 JSON")
    parser.add_argument("xls_path", help="輸入的 XLS 檔案路徑")
    parser.add_argument("-o", "--output", default="tw-zipcode.json", help="輸出的 JSON 檔案路徑 (預設: tw-zipcode.json)")
    args = parser.parse_args()

    convert(xls_path=args.xls_path, json_path=args.output)
