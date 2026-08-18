"""
Agent 02 — HKD: Phân tích ảnh thực địa bằng Claude Vision
──────────────────────────────────────────────────────────
LƯU Ý QUAN TRỌNG về GPS:
    - Ảnh gửi tới API dưới dạng pixel (base64) — LLM KHÔNG đọc được GPS từ EXIF
    - GPS phải được trích riêng bằng PIL/piexif TẠI BACKEND trước khi gửi ảnh
    - Trong demo: GPS được đọc từ metadata.json (mô phỏng đã trích EXIF sẵn)
    - GPS đi kèm ảnh như text context, KHÔNG nhúng trong ảnh
"""

import base64
import json
import os
from pathlib import Path
from typing import Optional

import anthropic


def _encode_image_base64(image_path: str) -> str:
    """Encode ảnh sang base64 để gửi Claude API."""
    with open(image_path, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")


def _get_image_media_type(image_path: str) -> str:
    """Xác định media type từ extension file."""
    ext = Path(image_path).suffix.lower()
    mapping = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    return mapping.get(ext, "image/jpeg")


def analyze_business_photos(
    image_paths: list[str],
    gps_data: Optional[dict] = None,
    declared_address: str = "",
    business_name: str = "",
) -> dict:
    """
    [SUB-AGENT — Claude Vision] Phân tích ảnh thực địa của cơ sở kinh doanh.

    Điểm học quan trọng:
        - GPS KHÔNG đọc từ ảnh — đã được trích riêng (từ metadata.json)
        - GPS được gửi cùng ảnh như text context
        - Claude chỉ mô tả pixel, không biết GPS

    Args:
        image_paths: Danh sách đường dẫn ảnh
        gps_data: GPS đã trích từ EXIF (dict với lat, lon, address, timestamp)
        declared_address: Địa chỉ khai báo của cơ sở
        business_name: Tên cơ sở kinh doanh

    Returns:
        dict: Kết quả phân tích ảnh
    """
    client = anthropic.Anthropic()

    # ---- Chuẩn bị GPS context (tách riêng, không từ ảnh) ----
    gps_context = ""
    if gps_data:
        gps_context = f"""
⚠️ THÔNG TIN GPS (đã trích từ EXIF metadata TRƯỚC KHI GỬI ẢNH — không đọc từ pixel):
- GPS trung bình: {gps_data.get('lat', 'N/A')}°N, {gps_data.get('lon', 'N/A')}°E
- Thời gian chụp: {gps_data.get('timestamp', 'N/A')}
- Địa chỉ khai báo: {declared_address}
"""

    # ---- Chuẩn bị content blocks: text + tất cả ảnh ----
    content = [
        {
            "type": "text",
            "text": f"""Bạn là chuyên viên thẩm định thực địa của ngân hàng.
Phân tích các ảnh site visit của cơ sở kinh doanh: **{business_name}**
Địa chỉ khai báo: {declared_address}
{gps_context}

Hãy phân tích và báo cáo:
1. **Mô tả thực tế**: Cơ sở trông như thế nào? Quy mô ước tính?
2. **Dấu hiệu hoạt động**: Có bằng chứng kinh doanh thực sự không? (biển hiệu, khách hàng, hàng hóa, thiết bị)
3. **Tình trạng cơ sở**: Mới/cũ? Được bảo trì tốt không?
4. **Ước tính quy mô**: Số bàn ăn/chỗ ngồi? Diện tích ước tính?
5. **Rủi ro**: Có dấu hiệu bất thường nào không?
6. **Kết luận**: Ảnh có nhất quán với mô tả HKD trong hồ sơ không?

Lưu ý: GPS đã được kiểm tra riêng ở bước xác minh địa điểm."""
        }
    ]

    # Thêm từng ảnh vào content
    valid_images = 0
    for path in image_paths:
        if not os.path.exists(path):
            continue
        try:
            encoded = _encode_image_base64(path)
            media_type = _get_image_media_type(path)
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": encoded,
                }
            })
            valid_images += 1
        except Exception as e:
            continue

    if valid_images == 0:
        return {
            "error": "Không có ảnh hợp lệ để phân tích",
            "num_images_analyzed": 0,
        }

    # ---- Gửi tới Claude vision ----
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1500,
        messages=[{"role": "user", "content": content}]
    )

    analysis_text = response.content[0].text

    return {
        "num_images_analyzed": valid_images,
        "gps_provided_as_context": gps_data is not None,
        "gps_note": "GPS được trích từ EXIF metadata tại backend (PIL/piexif), không đọc từ pixel ảnh",
        "analysis": analysis_text,
        "model_used": "claude-sonnet-4-6",
    }


def load_photo_metadata(metadata_path: str) -> dict:
    """
    Đọc metadata.json (mô phỏng EXIF GPS đã trích sẵn).

    Args:
        metadata_path: Đường dẫn tới metadata.json

    Returns:
        dict: Metadata bao gồm GPS trung bình và kết quả xác minh
    """
    with open(metadata_path, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    # Tính GPS trung bình từ tất cả ảnh
    photos = metadata.get("photos", [])
    if photos:
        avg_lat = sum(p["gps"]["latitude"] for p in photos) / len(photos)
        avg_lon = sum(p["gps"]["longitude"] for p in photos) / len(photos)
    else:
        avg_lat = metadata.get("location_verification", {}).get("photo_avg_coords", {}).get("latitude", 0)
        avg_lon = metadata.get("location_verification", {}).get("photo_avg_coords", {}).get("longitude", 0)

    return {
        "business_name": metadata.get("business_name"),
        "declared_address": metadata.get("declared_address"),
        "site_visit_date": metadata.get("site_visit_date"),
        "site_visit_officer": metadata.get("site_visit_officer"),
        "avg_lat": avg_lat,
        "avg_lon": avg_lon,
        "location_verification": metadata.get("location_verification", {}),
        "num_photos": len(photos),
        "photos": photos,
    }
