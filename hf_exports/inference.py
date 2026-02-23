import torch
import torch.nn as nn
from torchvision import transforms
from torchvision.models import efficientnet_b5
from PIL import Image

class_names = ["adware", "ransomware", "spyware", "trojan", "worm"]

imag_size = 456
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")

def load_model(model_path):
    model = efficientnet_b5(weights=None)
    model.classifier[1] = nn.Linear(
        model.classifier[1].in_features, len(class_names)
    )
    model.load_state_dict(torch.load(model_path, map_location=DEVICE))
    model.to(DEVICE)
    model.eval()
    return model

transform = transforms.Compose([
    transforms.Resize((imag_size, imag_size)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

def predict_image(image: Image.Image, model):
    image = transform(image).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        logits = model(image)
        probs = torch.softmax(logits, dim=1)[0]
        idx = torch.argmax(probs).item()
    return {
        "label": class_names[idx],
        "confidence": float(probs[idx])
    }