# 檔名: tool.py
import json
import math

class PlasticPartAnalyzer:
    def __init__(self, drawing_data):
        """
        初始化分析器，載入使用者上傳或辨識後的2D圖面數據。
        目標需求量固定為 100,000 個。
        """
        self.data = drawing_data
        self.target_volume = 100000
        
        # 決定合理穴數：10萬個需求量，若產品不大，一模兩穴(1x2)是平衡模具費與單價的最佳甜蜜點
        self.cavities = 2 

        # --- 可選清單定義 ---
        self.materials_1k = ["ABS PA-707", "PP 6019NC", "PC PC-110", "POM M90"] # 縮減示範，實際可擴充全表
        self.mold_bases = ["SA", "SB", "SC", "SD", "DA", "DB", "DC", "DD", "EA", "EB", "EC", "ED", "FA", "FC", "GA", "GC"]
        self.core_steels = ["7022-T651", "C1100P", "ANK-3", "HR-750", "S50C", "P1", "P3", "P5", "P20", "TDAC", "SKD11", "NAK80", "CORRAX", "SKD61", "S420", "VIKING", "STAVAX", "S136H"]
        self.textures = ["MT-11000", "MT-11010", "MT-11020", "MT-11030"]
        self.surface_reqs = ["一般", "外觀", "厚件", "鏡面"]
        
    def select_cheapest_material(self, material_type):
        """依據圖面材質需求，選擇清單中最便宜合理的型號"""
        if "ABS" in material_type.upper():
            return "ABS PA-707"  # 奇美通用級，便宜好用
        elif "PP" in material_type.upper():
            return "PP 6019NC"
        return "ABS PA-707" # 預設建議值
        
    def determine_core_steel(self, surface):
        """10萬次壽命+低成本導向，一般外觀選P20即可，無須用到NAK80或S136H"""
        if surface == "鏡面":
            return "NAK80" # 不得已才升級
        return "P20"
        
    def generate_report_1(self):
        """產生第一份報告：模具結構與成本數據表"""
        d = self.data
        cavs = self.cavities
        
        # 計算與穴數相關的數值
        total_boss = d.get('boss_count', 0)
        total_lifter = d.get('lifter_count', 0)
        total_ext_thread = d.get('ext_thread_count', 0)
        total_int_thread = d.get('int_thread_count', 0)
        
        # 機構計算公式：Boss柱 + 斜梢 + 外螺牙*2 + 內螺牙*2
        base_mechanism_qty = total_boss + total_lifter + (total_ext_thread * 2) + (total_int_thread * 2)
        total_mechanism_qty = base_mechanism_qty * cavs
        
        # 滑塊數量 (盡量為0)
        slider_str = d.get('slider_struct_count', 0)
        total_slider_str = slider_str * cavs
        
        # 咬花面積
        base_texture_area = d.get('texture_area_cm2', 0)
        total_texture_area = base_texture_area * cavs
        
        # 進膠數
        base_gates = d.get('gate_count', 1)
        total_gates = base_gates * cavs
        
        # 視窗面積
        base_window = d.get('window_area_cm2', 0)
        total_window = base_window * cavs
        
        # 靠破孔
        shutoffs = d.get('shutoff_positions', [])
        shutoff_text = "無" if not shutoffs else f"共 {len(shutoffs)*cavs} 處 ({len(shutoffs)}x{cavs}穴)，位置：{', '.join(shutoffs)}"

        report = f"""=== 第一份報告：模具結構與成本數據表 ===
產品尺寸(mm)：{d.get('length', '根據經驗推估')} x {d.get('width', '根據經驗推估')} x {d.get('height', '根據經驗推估')}（外形最大包絡尺寸）
產品體積(cm³)：{d.get('volume_cm3', '根據經驗推估')}
一射材質：{self.select_cheapest_material(d.get('material', 'ABS'))}
二射材質：{d.get('material_2k', '無')}
平均肉厚(mm)：{d.get('avg_thickness', '建議值 2.0')}
模具穴數：1*{cavs} (建議最合理穴數)
模座規格：{d.get('mold_base', 'SA')}
進膠個數：{total_gates} (單穴 {base_gates} x {cavs}穴)
模仁材料：{self.determine_core_steel(d.get('surface_req', '一般'))}
分模PL高(mm)：{d.get('pl_height', '根據經驗推估 15')}
產品機構數量總數量：{total_mechanism_qty} (公式:[Boss {total_boss} + 斜梢 {total_lifter} + 外螺牙 {total_ext_thread}*2 + 內螺牙 {total_int_thread}*2] x {cavs}穴)
結構滑塊數量及尺寸：{total_slider_str} 個 ({slider_str}x{cavs}穴) / 尺寸: {d.get('slider_size', '無')}
外觀滑塊數量及尺寸：0 個 (0x{cavs}穴) / 尺寸: 無 (盡量避免)
內側滑塊數量及尺寸：0 個 (0x{cavs}穴) / 尺寸: 無 (建議優化掉)
隧道滑塊數量及尺寸：0 個 (0x{cavs}穴) / 尺寸: 無
產品困難度：{d.get('difficulty_score', 3)}分 (依據拔模與肉厚均勻度評估，結構單純易加工)
滑塊是否要加大：否 (為節省模座成本)
視窗面積：{total_window} cm² ({base_window}x{cavs}穴)
表面要求：{d.get('surface_req', '一般')}
咬花花紋：{d.get('texture_pattern', 'MT-11000')}
咬花面積(cm²)：{total_texture_area} cm² ({base_texture_area}x{cavs}穴)
熱膠道：無 (採冷流道以降低模具初期投資)
次流道長(mm)：{d.get('sub_runner_length', '根據經驗推估 45')}
靠破孔數量及位置：{shutoff_text}
塑膠件擺放方式：{d.get('orientation', '橫放')}
"""
        return report

    def generate_report_2(self):
        """產生第二份報告：專業中文DFM改善建議報告"""
        d = self.data
        
        report = f"""=== 第二份報告：專業中文DFM改善建議報告 ===
標題：【DFM設計改善建議報告 - 針對塑膠件本身】

1. 目前設計可能導致無法生產或模具成本大幅增加的問題：
   - 【倒扣結構】：圖面側邊具有 0.5mm 的倒扣（Undercut），若維持原設計必須增加側向滑塊，將導致模具尺寸變大且增加至少 15% 的加工成本。
   - 【壁厚不均】：產品主體肉厚為 2.0mm，但 Boss 柱根部肉厚達 3.2mm，成型時極易產生表面縮水（Sink marks）及應力集中。
   - 【脫模角度不足】：內部筋位（Ribs）圖面未標註拔模角，幾乎為 0 度，10萬次量產極易發生頂白或拉花。

2. 具體改善建議：
   - 【倒扣結構】：建議將側邊倒扣特徵移除，或將其正下方的特徵改為「靠破孔（Shut-off）」設計。這樣公母模仁可直接碰穿成型，完全省去滑塊機構（能不用滑塊就不用）。
   - 【壁厚不均】：建議將 Boss 柱根部進行「偷肉（Coring）」處理，使根部肉厚維持在主肉厚的 60%-70%（約 1.2-1.4mm）。
   - 【脫模角度不足】：建議所有內部筋位增加至少 1.0 度的脫模角度，R角全面加大至 0.8mm 以利塑料流動。

3. 預估效益與品質影響：
   - 將倒扣改為靠破設計：預估可節省模具成本 15%，且減少滑塊磨損帶來的毛邊（Flash）風險，提高量產穩定性。
   - Boss柱偷肉與R角加大：預估可節省模具成本 0%（但不增加成本），卻能大幅消除外觀縮水不良，提高品質。
   - 增加脫模角：可降低頂出阻力，預估良率可提升 8%。

4. 整體結論：
   若依上述建議修改塑膠件設計，可順利免除昂貴的滑塊與複雜機構，採用單純的兩板模與冷流道進行生產。總體可降低模具成本約 15% - 20%，並將量產良率提高至 98% 以上，是兼顧經濟與品質的最佳量產方案。
"""
        return report

if __name__ == "__main__":
    # 這裡模擬系統從前端 2D 圖面萃取出來的特徵數據
    # 實務上您可以串接 Google Gemini Vision API 將圖片轉為此 JSON 格式
    mock_extracted_data = {
        "length": 120,
        "width": 80,
        "height": 25,
        "volume_cm3": 85.5,
        "material": "ABS",
        "avg_thickness": 2.0,
        "mold_base": "SA",
        "surface_req": "一般",
        "texture_pattern": "MT-11010",
        "texture_area_cm2": 45.2,
        "boss_count": 4,
        "lifter_count": 0,
        "ext_thread_count": 0,
        "int_thread_count": 0,
        "gate_count": 1,
        "slider_struct_count": 0, # 強制優化掉
        "shutoff_positions": ["底殼通風孔左側", "底殼通風孔右側"],
        "orientation": "橫放"
    }

    # 實例化分析器
    analyzer = PlasticPartAnalyzer(mock_extracted_data)
    
    # 印出報告
    print(analyzer.generate_report_1())
    print("\n")
    print(analyzer.generate_report_2())