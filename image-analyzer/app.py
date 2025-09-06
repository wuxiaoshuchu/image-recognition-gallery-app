import os
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename
from vision_core import analyze_image # 从我们自己的文件里导入核心分析函数

# 初始化Flask App
app = Flask(__name__)

# 设置一个文件夹用于临时存放上传的图片
UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# 允许上传的文件类型
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/analyze-image', methods=['POST'])
def upload_and_analyze_image():
    # 1. 检查请求中是否包含文件部分
    if 'image' not in request.files:
        return jsonify({"error": "请求中缺少'image'文件部分"}), 400

    file = request.files['image']

    # 2. 检查用户是否选择了文件
    if file.filename == '':
        return jsonify({"error": "未选择任何文件"}), 400

    # 3. 检查文件类型是否合法并保存文件
    if file and allowed_file(file.filename):
        # 使用安全的文件名，防止恶意攻击
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 4. 【核心】调用我们的AI分析函数
        print(f"收到文件 '{filename}', 正在调用AI核心进行分析...")
        try:
            labels = analyze_image(filepath)
            print(f"分析完成, 结果: {labels}")
            # 5. 将分析结果以JSON格式返回
            return jsonify({"labels": labels})
        except Exception as e:
            return jsonify({"error": f"分析过程中出现错误: {e}"}), 500
    else:
        return jsonify({"error": "不允许的文件类型"}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)