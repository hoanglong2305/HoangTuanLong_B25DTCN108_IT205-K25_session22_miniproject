import logging

logging.basicConfig(
    level=logging.DEBUG, 
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

def show_devices(devices_list):
    logger.debug(f"Đang hiển thị danh sách {len(devices_list)} thiết bị.")
    
    if not devices_list:
        print("Hệ thống hiện chưa có thiết bị giám sát nào!")
        return

    print(f"{'MÃ THIẾT BỊ':<15} | {'VỊ TRÍ PHÂN XƯỞNG':<25} | {'CHỈ SỐ CŨ':>15} | {'CHỈ SỐ MỚI':>15} | {'TRẠNG THÁI':<15}")
    print("-" * 95)

    for dev in devices_list:
        print(f"{dev['id']:<15} | {dev['location']:<25} | {dev['old_index']:>15.2f} | {dev['new_index']:>15.2f} | {dev['status']:<15}")

def update_indices(devices_list):
    logger.debug("Bắt đầu quy trình cập nhật chỉ số (Check-in).")
    
    dev_id = input("Nhập mã thiết bị cần cập nhật chỉ số: ").strip()

    target_dev = next((d for d in devices_list if d['id'] == dev_id), None)
    
    if not target_dev:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        return

    while True:
        try:
            old_idx = float(input("Nhập chỉ số cũ: "))
            new_idx = float(input("Nhập chỉ số mới: "))

            if old_idx < 0 or new_idx < 0:
                print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
                logger.error("[Lỗi]: Kỹ thuật viên nhập số âm.")
                continue

            if new_idx < old_idx:
                print("[Lỗi] (ERR-E02): Số liệu lỗi! Chỉ số mới không được nhỏ hơn chỉ số cũ!")
                logger.error("[Lỗi]: Kỹ thuật viên nhập chỉ số mới nhỏ hơn chỉ số cũ.")
                continue

            target_dev['old_index'] = old_idx
            target_dev['new_index'] = new_idx
            print(f"[Thành công]: Đã cập nhật chỉ số cho thiết bị {dev_id}.")
            logger.info(f"[Thành công]: Đã check-in số liệu cho thiết bị {dev_id}")
            break
            
        except ValueError:
            print("[Lỗi] (ERR-E03): Định dạng không hợp lệ! Chỉ số điện phải là số lớn hơn hoặc bằng 0!")
            logger.error("[Lỗi]: Kỹ thuật viên nhập sai định dạng số tại ô chỉ số điện.")

def trigger_overload_alert(devices_list):
    logger.debug("Kiểm tra trạng thái quá tải thiết bị.")
    
    dev_id = input("Nhập mã thiết bị cần kiểm tra: ").strip()
    target_dev = next((d for d in devices_list if d['id'] == dev_id), None)

    if not target_dev:
        print("[Lỗi] (ERR-E01): Mã thiết bị này không tồn tại trong danh sách hệ thống!")
        return

    consumption = target_dev['new_index'] - target_dev['old_index']
    
    if consumption > 5000:
        if target_dev['status'] == "Overload":
            print("[Lỗi] (ERR-E04): Thao tác bị hủy! Thiết bị này đã được kích hoạt trạng thái OVERLOAD từ trước!")
        else:
            target_dev['status'] = "Overload"
            print(f"[Thành công]: Thiết bị {dev_id} đã được chuyển sang trạng thái OVERLOAD.")
            logger.warning(f"[Cảnh báo]: Thiết bị {dev_id} đã vượt ngưỡng tiêu thụ an toàn, chuyển sang OVERLOAD!")
    else:
        print(f"[Thông báo]: Thiết bị {dev_id} tiêu thụ {consumption:.2f} kWh, hiện vẫn trong ngưỡng an toàn.")

def calculate_energy_financials(devices_list):
    logger.debug(f"Đang tính toán chi phí năng lượng cho {len(devices_list)} thiết bị")
    
    if not devices_list:
        return (0.0, 0.0, 0.0)

    total_kwh = sum((dev['new_index'] - dev['old_index']) for dev in devices_list)
    base_price = 3000.0
    discount_percent = 0.0

    if total_kwh >= 50000:
        discount_percent = 3.0

    total_cost = total_kwh * base_price
    final_cost = total_cost * (1 - discount_percent / 100)

    return (float(total_kwh), float(discount_percent), float(final_cost))



devices_list = [
    {"id": "M01", "location": "Mechanical Shop A", "old_index": 1200.0, "new_index": 2000.0, "status": "Normal"},
    {"id": "M02", "location": "Electrical Shop B", "old_index": 500.0, "new_index": 53000.0, "status": "Normal"},
    {"id": "M03", "location": "Server Room", "old_index": 15000.0, "new_index": 15000.0, "status": "Overload"}
]

while True:
    print("\n" + "="*50)
    print("  SMART ENERGY MONITOR - PHÒNG CƠ ĐIỆN  ")
    print("="*50)
    print("1. Xem danh sách thiết bị giám sát")
    print("2. Cập nhật chỉ số điện tiêu thụ (Check-in)")
    print("3. Kích hoạt trạng thái cảnh báo quá tải")
    print("4. Tính tổng lượng điện & Chi phí năng lượng")
    print("5. Thoát chương trình")
    print("="*50)
    
    try:
        choice = int(input("Mời chọn chức năng (1-5): "))
        
        if choice == 1:
            show_devices(devices_list)
        elif choice == 2:
            update_indices(devices_list)
        elif choice == 3:
            trigger_overload_alert(devices_list)
        elif choice == 4:
            kwh, discount, cost = calculate_energy_financials(devices_list)
            print("\n--- BÁO CÁO TÀI CHÍNH NĂNG LƯỢNG ---")
            print(f"Tổng lượng điện tiêu thụ : {kwh:,.2f} kWh")
            print(f"Chiết khấu áp dụng        : {discount}%")
            print(f"Tổng tiền thanh toán     : {cost:,.0f} VND")
        elif choice == 5:
            print("Thoát chương trình thành công. Hẹn gặp lại!")
            break
        else:
            print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
    except ValueError:
        print("[Lỗi] (ERR-E05): Lựa chọn sai! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 5!")
        logger.error("[Lỗi]: Người dùng nhập sai định dạng số tại Menu chính.")