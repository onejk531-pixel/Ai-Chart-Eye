import io, os, base64
from fastapi import UploadFile
from model import ChartPatternModel
import torch
from torchvision import transforms
from PIL import Image
from gradcam import make_gradcam

def load_model(path='models/chart_model.pth'):
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = ChartPatternModel(num_classes=3)
    if os.path.exists(path):
        ck = torch.load(path, map_location=device)
        state = ck.get('state', ck)
        model.load_state_dict(state)
    model.to(device)
    model.eval()
    return model, device

MODEL, DEVICE = None, None
TRANS = transforms.Compose([transforms.Resize((128,128)), transforms.ToTensor()])

async def predict_file(upload_file: UploadFile, heatmap: bool = False):
    global MODEL, DEVICE
    if MODEL is None:
        MODEL, DEVICE = load_model()
    data = await upload_file.read()
    img = Image.open(io.BytesIO(data)).convert('RGB')
    tensor = TRANS(img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        out = MODEL(tensor)
        probs = torch.softmax(out, dim=1)[0]
        conf, idx = torch.max(probs, 0)
    labels = ['head_and_shoulders','triangle','double_top']
    result = {'pattern': labels[idx], 'confidence': float(conf)}
    if heatmap:
        try:
            overlay = make_gradcam(MODEL, img, target_index=idx.item(), size=128)
            buf = io.BytesIO(); overlay.save(buf, format='PNG'); b64 = base64.b64encode(buf.getvalue()).decode('ascii')
            result['heatmap_base64'] = b64
        except Exception as e:
            result['heatmap_error'] = str(e)
    return result
