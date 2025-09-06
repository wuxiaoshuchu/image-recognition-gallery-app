import torch
from torchvision import models, transforms
from PIL import Image
import json

# 1. 加载一个预训练好的、强大的ResNet-50模型
# eval()模式表示我们只用它来做预测，不进行训练
print("正在加载预训练的ResNet-50模型...")
model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
model.eval()
print("模型加载完毕。")

# 2. 加载ImageNet的类别标签
with open('imagenet_class_index.json') as f:
    class_idx = json.load(f)
    idx_to_label = [class_idx[str(k)][1] for k in range(len(class_idx))]

# 3. 定义一个图像预处理的“流水线”
preprocess = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

def analyze_image(image_path):
    """
    接收一个图片文件的路径，返回前5个最可能的物体标签。
    """
    try:
        img = Image.open(image_path).convert("RGB")
        img_t = preprocess(img)
        batch_t = torch.unsqueeze(img_t, 0)
        
        with torch.no_grad():
            out = model(batch_t)
        
        _, indices = torch.sort(out, descending=True)
        top5_indices = indices[0][:5]
        top5_labels = [idx_to_label[idx] for idx in top5_indices]
        
        return top5_labels

    except Exception as e:
        return f"分析图片时出错: {e}"

# --- 这是一个简单的测试区 ---
if __name__ == '__main__':
    test_image_path = 'test_image.jpg'
    
    try:
        print(f"\n正在分析图片: {test_image_path}")
        labels = analyze_image(test_image_path)
        print("分析结果 (Top 5):")
        print(labels)
    except FileNotFoundError:
        print(f"\n错误: 找不到测试图片 '{test_image_path}'。请确保你已经下载了一张图片并把它命名为test_image.jpg放在了同一个文件夹里。")