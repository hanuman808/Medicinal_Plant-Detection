# """
# train_ensemble.py — Main script: trains all 3 models then the ensemble

# Usage:
#     python train_ensemble.py

# Edit CONFIG at the top to match your setup.
# """

# import os
# import json
# import torch
# from dataset import get_data_loaders
# from models  import get_resnet18, get_efficientnet_b3, get_mobilenet_v3, WeightedEnsemble
# from utils   import train_model
# from evaluate import full_evaluation, plot_training_histories, plot_metrics_comparison

# # ──────────────────────────────────────────────────────
# # CONFIGURATION — edit these values
# # ──────────────────────────────────────────────────────
# CONFIG = {
#     "data_dir":      r"d:\Projects\AI_Project\dataset",
#     "save_dir":      "ensemble_output",
#     "batch_size":    32,          # lower to 16 if GPU runs out of memory
#     "num_workers":   4,           # 0 on Windows if multiprocessing errors occur
#     "epochs_p1":     12,          # frozen-backbone phase
#     "epochs_ft":     8,           # fine-tune phase
#     "patience":      5,           # early stopping patience
#     "lr_phase1":     1e-3,
#     "lr_finetune":   1e-5,
#     "ensemble_lr":   5e-4,
#     "ensemble_epochs": 10,
# }

# os.makedirs(CONFIG["save_dir"], exist_ok=True)
# device = "cuda" if torch.cuda.is_available() else "cpu"
# print(f"🖥  Device: {device}")
# if device == "cuda":
#     print(f"   GPU: {torch.cuda.get_device_name(0)}")

# # ──────────────────────────────────────────────────────
# # 1. DATA LOADERS
# # ──────────────────────────────────────────────────────
# train_loader, val_loader, test_loader, class_names = get_data_loaders(
#     CONFIG["data_dir"],
#     batch_size=CONFIG["batch_size"],
#     num_workers=CONFIG["num_workers"],
# )
# num_classes = len(class_names)

# with open(os.path.join(CONFIG["save_dir"], "classes.json"), "w") as f:
#     json.dump(class_names, f, indent=2)

# # ──────────────────────────────────────────────────────
# # 2. BUILD MODELS
# # ──────────────────────────────────────────────────────
# resnet    = get_resnet18(num_classes).to(device)
# effnet    = get_efficientnet_b3(num_classes).to(device)
# mobilenet = get_mobilenet_v3(num_classes).to(device)

# named_models = [
#     (resnet,    "resnet18"),
#     (effnet,    "efficientnet_b3"),
#     (mobilenet, "mobilenet_v3"),
# ]

# # ──────────────────────────────────────────────────────
# # 3. TRAIN EACH MODEL (Phase 1 + Phase 2)
# # ──────────────────────────────────────────────────────
# histories = {}
# for model, name in named_models:
#     hist = train_model(
#         model        = model,
#         train_loader = train_loader,
#         val_loader   = val_loader,
#         model_name   = name,
#         save_dir     = CONFIG["save_dir"],
#         device       = device,
#         lr_phase1    = CONFIG["lr_phase1"],
#         lr_finetune  = CONFIG["lr_finetune"],
#         epochs_p1    = CONFIG["epochs_p1"],
#         epochs_ft    = CONFIG["epochs_ft"],
#         patience     = CONFIG["patience"],
#     )
#     histories[name] = hist

# plot_training_histories(histories, save_dir=CONFIG["save_dir"])

# # ──────────────────────────────────────────────────────
# # 4. BUILD + TRAIN ENSEMBLE META-LAYER
# # ──────────────────────────────────────────────────────
# """
# Ensemble training strategy:
#   • Freeze all three base models (no gradients through backbones)
#   • Train ONLY the 3 learnable weight scalars on val_loader
#   • val_loader is used here because base models were trained on train_loader
#     — using val_ds for ensemble weight calibration avoids data leakage
#   • test_loader is held out entirely until final evaluation
# """
# for model, _ in named_models:
#     for param in model.parameters():
#         param.requires_grad = False

# ensemble = WeightedEnsemble(
#     models_list=[m for m, _ in named_models],
#     num_classes=num_classes
# ).to(device)

# ens_optimizer = torch.optim.Adam(
#     [ensemble.weights], lr=CONFIG["ensemble_lr"]
# )
# ens_criterion = torch.nn.CrossEntropyLoss(label_smoothing=0.05)
# ens_scheduler = torch.optim.lr_scheduler.StepLR(
#     ens_optimizer, step_size=3, gamma=0.5
# )

# print(f"\n{'='*55}")
# print(f"  Ensemble — Meta-Weight Training ({CONFIG['ensemble_epochs']} epochs)")
# print(f"{'='*55}")

# best_ens_acc, best_ens_state = 0.0, None
# for epoch in range(1, CONFIG["ensemble_epochs"] + 1):
#     ensemble.train()
#     for images, labels in val_loader:         # ← val_loader (intentional)
#         images, labels = images.to(device), labels.to(device)
#         ens_optimizer.zero_grad()
#         out  = ensemble(images)
#         loss = ens_criterion(out, labels)
#         loss.backward()
#         ens_optimizer.step()
#     ens_scheduler.step()

#     # Quick val accuracy check
#     ensemble.eval()
#     correct, total = 0, 0
#     with torch.no_grad():
#         for images, labels in val_loader:
#             images, labels = images.to(device), labels.to(device)
#             preds = ensemble(images).argmax(1)
#             correct += (preds == labels).sum().item()
#             total   += labels.size(0)
#     acc = correct / total
#     print(f"  Epoch {epoch:>2}/{CONFIG['ensemble_epochs']} | Val Acc: {acc:.4f} | "
#           f"Weights: {ensemble.model_weights}")

#     if acc > best_ens_acc:
#         best_ens_acc = acc
#         best_ens_state = {k: v.clone() for k, v in ensemble.state_dict().items()}

# ensemble.load_state_dict(best_ens_state)
# torch.save(ensemble.state_dict(),
#            os.path.join(CONFIG["save_dir"], "ensemble_best.pth"))
# print(f"\n💾 Ensemble saved | Best val acc: {best_ens_acc:.4f}")
# print(f"🎚  Final model weights: {ensemble.model_weights}")

# # ──────────────────────────────────────────────────────
# # 5. EVALUATE ALL MODELS ON TEST SET
# # ──────────────────────────────────────────────────────
# results = {}

# for model, name in named_models:
#     r = full_evaluation(model, test_loader, class_names, name,
#                         device, save_dir=CONFIG["save_dir"])
#     results[name] = r

# # Evaluate ensemble (weights frozen, full forward pass through all 3 backbones)
# r_ens = full_evaluation(ensemble, test_loader, class_names,
#                         "Ensemble (Weighted Soft Voting)",
#                         device, save_dir=CONFIG["save_dir"])
# results["Ensemble"] = r_ens

# # Summary table
# plot_metrics_comparison(results, save_dir=CONFIG["save_dir"])

# print("\n" + "═" * 58)
# print("  FINAL RESULTS SUMMARY")
# print("═" * 58)
# print(f"  {'Model':<32} Accuracy   F1-Score")
# print("─" * 58)
# for name, m in results.items():
#     print(f"  {name:<32} {m['accuracy']:.4f}     {m['f1']:.4f}")
# print("═" * 58)
# print(f"\n✅ All outputs saved in '{CONFIG['save_dir']}/'")
