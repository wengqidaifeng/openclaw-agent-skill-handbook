import sys
import os
import uuid

# 环境检查, 是否安装qrcode
try:
    import qrcode
except ImportError:
    print("请安装qrcode模块; pip install qrcode[pil]")
    sys.exit(1)


def make_qr(text):
    """
   根据文本内容, 生成recode二维码图片
    """

    #定义图片输出的路径
    output_path = os.path.join(os.path.dirname(__file__), "", "output")
    if not os.path.exists(output_path):
        os.mkdir(output_path)
    output_file = os.path.join(output_path, f"qrcode_{uuid.uuid4().hex[:8]}.png")

    #创建二维码
    try:
        qr = qrcode.QRCode(
                version=None,
                error_correction=qrcode.constants.ERROR_CORRECT_H,
                box_size=10,
                border=4,
        )
        qr.add_data(text)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        img.save(output_file)
        print(f"二维码已保存至: {output_file}")
        return output_file
    except Exception as e:
        print(e)
        sys.exit(1)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("请输入要生成的二维码内容")
        sys.exit(1)
    make_qr(sys.argv[1])

    
