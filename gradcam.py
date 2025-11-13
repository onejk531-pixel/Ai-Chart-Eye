from io import BytesIO
from PIL import Image
import numpy as np
import cv2
import torch
from torchvision import transforms

def make_gradcam(model, img_pil, target_index=None, size=128):
    model.eval()
    device = next(model.parameters()).device
    preprocess = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])
    ])
    input_tensor = preprocess(img_pil).unsqueeze(0).to(device)
    last_conv = None
    for name, module in model.named_modules():
        if isinstance(module, torch.nn.Conv2d):
            last_conv = module
    if last_conv is None:
        raise RuntimeError('No conv layer found')
    activations = None
    gradients = None
    def forward_hook(module, inp, out):
        nonlocal activations
        activations = out.detach()
    def backward_hook(module, grad_in, grad_out):
        nonlocal gradients
        gradients = grad_out[0].detach()
    fh = last_conv.register_forward_hook(forward_hook)
    bh = last_conv.register_full_backward_hook(backward_hook)
    out = model(input_tensor)
    probs = torch.softmax(out[0], dim=0)
    if target_index is None:
        target_index = torch.argmax(probs).item()
    score = out[0, target_index]
    model.zero_grad()
    score.backward(retain_graph=True)
    pooled_gradients = torch.mean(gradients, dim=[0,2,3])
    activ = activations[0]
    cam = torch.zeros(activ.shape[1:], dtype=torch.float32).to(device)
    for i in range(len(pooled_gradients)):
        cam += pooled_gradients[i] * activ[i]
    cam = cam.cpu().numpy()
    cam = np.maximum(cam, 0)
    cam = cam - cam.min()
    if cam.max() != 0:
        cam = cam / cam.max()
    cam = cv2.resize(cam, img_pil.size)
    heatmap = (cam * 255).astype('uint8')
    heatmap = cv2.applyColorMap(heatmap, cv2.COLORMAP_JET)
    orig = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)
    overlay = cv2.addWeighted(orig, 0.6, heatmap, 0.4, 0)
    overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)
    img_overlay = Image.fromarray(overlay)
    fh.remove(); bh.remove()
    return img_overlay
