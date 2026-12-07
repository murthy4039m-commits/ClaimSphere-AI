from pathlib import Path
from PIL import Image

IMAGE_DIR = Path("data/sample_claims/multi_view")
OUTPUT_DIR = IMAGE_DIR / "optimized"

OUTPUT_DIR.mkdir(exist_ok=True)

IMAGE_NAMES = [
    "front.png",
    "rear.png",
    "left_side.png",
    "right_side.png",
]

for name in IMAGE_NAMES:
    image_path = IMAGE_DIR / name

    with Image.open(image_path) as image:
        image = image.convert("RGB")
        image.thumbnail((1600, 1600))

        output_path = OUTPUT_DIR / f"{image_path.stem}.jpg"

        image.save(
            output_path,
            "JPEG",
            quality=85,
            optimize=True,
        )

        print(
            f"{name} -> {output_path.name} | "
            f"{image.size[0]}x{image.size[1]} | "
            f"{output_path.stat().st_size / 1024:.1f} KB"
        )

print("\nImage optimization completed!")