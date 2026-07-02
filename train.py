# import torch
# import torch.nn as nn
# import torch.optim as optim
# import json

# from dataset import get_data_loaders
# from model import get_model
# from utils import train_epoch, evaluate

# DATA_DIR = r"d:\Projects\AI_Project\dataset"


# def main():
#     device = "cuda" if torch.cuda.is_available() else "cpu"
#     print("Using device:", device)

#     # 📦 Load data
#     train_loader, val_loader, test_loader, classes = get_data_loaders(DATA_DIR)

#     # 🧠 Load model
#     model = get_model(len(classes)).to(device)

#     # 🎯 Loss + Optimizer
#     criterion = nn.CrossEntropyLoss()
#     optimizer = optim.Adam(model.parameters(), lr=0.0005)

#     EPOCHS = 10
#     best_acc = 0

#     print("\n🚀 Training Started...\n")
# # 
#     for epoch in range(EPOCHS):

#         train_loss, train_acc = train_epoch(
#             model, train_loader, criterion, optimizer, device
#         )

#         val_loss, val_acc = evaluate(
#             model, val_loader, criterion, device
#         )

#         print(f"Epoch {epoch+1}/{EPOCHS} | "
#               f"Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.4f} | "
#               f"Val Acc: {val_acc:.4f}")

#         if val_acc > best_acc:
#             best_acc = val_acc
#             torch.save(model.state_dict(), "best_model.pth")
#             print("✅ Best model saved!")

#     # 🧪 Test
#     test_loss, test_acc = evaluate(
#         model, test_loader, criterion, device
#     )

#     print(f"\n🎯 Final Test Accuracy: {test_acc:.4f}")

#     # 💾 Save classes
#     with open("classes.json", "w") as f:
#         json.dump(classes, f)

#     print("✅ Classes saved!")


# # 🔥 IMPORTANT FIX FOR WINDOWS
# if __name__ == "__main__":
#     main()