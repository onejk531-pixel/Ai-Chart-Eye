import os
from PIL import Image
import torch
import torch.nn as nn
import torch.optim as optim
from torchvision import transforms
from torch.utils.data import Dataset, DataLoader
import pandas as pd
from model import ChartPatternModel

class ChartDataset(Dataset):
    def __init__(self, root_dir, csv_file=None, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.files = []
        if csv_file and os.path.exists(csv_file):
            df = pd.read_csv(csv_file)
            for i,row in df.iterrows():
                self.files.append((row['file'], int(row['label'])))
        else:
            classes = sorted(os.listdir(root_dir))
            for idx,cls in enumerate(classes):
                cls_dir = os.path.join(root_dir, cls)
                if os.path.isdir(cls_dir):
                    for f in os.listdir(cls_dir):
                        if f.lower().endswith(('.png','.jpg','.jpeg')):
                            self.files.append((os.path.join(cls, f), idx))
    def __len__(self):
        return len(self.files)
    def __getitem__(self, idx):
        path, label = self.files[idx]
        full = os.path.join(self.root_dir, path)
        img = Image.open(full).convert('RGB')
        if self.transform:
            img = self.transform(img)
        return img, label


def train(root='data/sample', epochs=3):
    transform = transforms.Compose([transforms.Resize((128,128)), transforms.ToTensor()])
    ds = ChartDataset(root, transform=transform)
    dl = DataLoader(ds, batch_size=4, shuffle=True)
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = ChartPatternModel(num_classes=3).to(device)
    crit = nn.CrossEntropyLoss()
    opt = optim.Adam(model.parameters(), lr=1e-3)
    for e in range(epochs):
        running=0.0
        for imgs,labels in dl:
            imgs,labels = imgs.to(device), labels.to(device)
            opt.zero_grad()
            out = model(imgs)
            loss = crit(out, labels)
            loss.backward()
            opt.step()
            running += loss.item()
        print(f'Epoch {e+1}, loss {running/len(dl):.4f}')
    os.makedirs('models', exist_ok=True)
    torch.save({'state': model.state_dict()}, 'models/chart_model.pth')
    print('Model saved to models/chart_model.pth')

if __name__=='__main__':
    train()
