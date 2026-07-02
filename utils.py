# # """
# # utils.py — Training loop, evaluation, early stopping, checkpointing
# #           with AMP mixed-precision (torch.cuda.amp)
# # """

# # import os
# # import copy
# # import torch
# # import torch.nn as nn
# # from torch.cuda.amp import GradScaler, autocast


# # # ─────────────────────────────────────────────
# # # Early Stopping
# # # ─────────────────────────────────────────────
# # class EarlyStopping:
# #     def __init__(self, patience: int = 5, min_delta: float = 1e-4,
# #                  mode: str = "max", verbose: bool = True):
# #         self.patience   = patience
# #         self.min_delta  = min_delta
# #         self.mode       = mode
# #         self.verbose    = verbose
# #         self.counter    = 0
# #         self.best_score = None
# #         self.stop       = False
# #         self.best_state = None

# #     def __call__(self, score: float, model: nn.Module) -> bool:
# #         improved = (
# #             self.best_score is None or
# #             (self.mode == "max" and score > self.best_score + self.min_delta) or
# #             (self.mode == "min" and score < self.best_score - self.min_delta)
# #         )
# #         if improved:
# #             self.best_score = score
# #             self.best_state = copy.deepcopy(model.state_dict())
# #             self.counter    = 0
# #             if self.verbose:
# #                 print(f"   ✅ Improved → {score:.4f}")
# #         else:
# #             self.counter += 1
# #             if self.verbose:
# #                 print(f"   ⚠️  No improvement ({self.counter}/{self.patience})")
# #             if self.counter >= self.patience:
# #                 self.stop = True
# #         return self.stop

# #     def restore_best(self, model: nn.Module):
# #         if self.best_state:
# #             model.load_state_dict(self.best_state)
# #             print("   🔄 Best weights restored.")


# # # ─────────────────────────────────────────────
# # # One training epoch  (with AMP)
# # # ─────────────────────────────────────────────
# # def train_epoch(model, loader, criterion, optimizer, device, scaler=None):
# #     model.train()
# #     total_loss, correct, total = 0.0, 0, 0

# #     for images, labels in loader:
# #         images, labels = images.to(device, non_blocking=True), \
# #                          labels.to(device, non_blocking=True)
# #         optimizer.zero_grad(set_to_none=True)

# #         if scaler is not None:                      # mixed precision
# #             with autocast():
# #                 logits = model(images)
# #                 loss   = criterion(logits, labels)
# #             scaler.scale(loss).backward()
# #             scaler.unscale_(optimizer)
# #             torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
# #             scaler.step(optimizer)
# #             scaler.update()
# #         else:
# #             logits = model(images)
# #             loss   = criterion(logits, labels)
# #             loss.backward()
# #             torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
# #             optimizer.step()

# #         total_loss += loss.item() * images.size(0)
# #         correct    += (logits.argmax(1) == labels).sum().item()
# #         total      += images.size(0)

# #     return total_loss / total, correct / total


# # # ─────────────────────────────────────────────
# # # Evaluation (val or test)
# # # ─────────────────────────────────────────────
# # @torch.no_grad()
# # def evaluate(model, loader, criterion, device):
# #     model.eval()
# #     total_loss, correct, total = 0.0, 0, 0

# #     for images, labels in loader:
# #         images, labels = images.to(device, non_blocking=True), \
# #                          labels.to(device, non_blocking=True)
# #         with autocast():
# #             logits = model(images)
# #             loss   = criterion(logits, labels)
# #         total_loss += loss.item() * images.size(0)
# #         correct    += (logits.argmax(1) == labels).sum().item()
# #         total      += images.size(0)

# #     return total_loss / total, correct / total


# # # ─────────────────────────────────────────────
# # # Full training routine (both phases)
# # # ─────────────────────────────────────────────
# # def train_model(
# #     model,
# #     train_loader,
# #     val_loader,
# #     model_name: str,
# #     save_dir: str,
# #     device: str,
# #     lr_phase1:    float = 1e-3,
# #     lr_finetune:  float = 1e-5,
# #     epochs_p1:    int   = 12,
# #     epochs_ft:    int   = 8,
# #     patience:     int   = 5,
# #     unfreeze_all: bool  = False,
# # ):
# #     """
# #     Two-phase training:
# #       Phase 1 → frozen backbone, train head only  (high LR, fast convergence)
# #       Phase 2 → unfreeze last blocks, low LR       (careful fine-tuning)
# #     """
# #     os.makedirs(save_dir, exist_ok=True)
# #     criterion = nn.CrossEntropyLoss(label_smoothing=0.1)
# #     scaler    = GradScaler() if device == "cuda" else None
# #     history   = {"train_loss": [], "train_acc": [], "val_loss": [], "val_acc": []}

# #     # ── Phase 1 ──────────────────────────────
# #     print(f"\n{'='*55}")
# #     print(f"  {model_name}  |  Phase 1 — Head Training")
# #     print(f"{'='*55}")

# #     trainable_params = [p for p in model.parameters() if p.requires_grad]
# #     optimizer  = torch.optim.Adam(trainable_params, lr=lr_phase1, weight_decay=1e-4)
# #     scheduler  = torch.optim.lr_scheduler.CosineAnnealingLR(
# #         optimizer, T_max=epochs_p1, eta_min=lr_phase1 * 0.01
# #     )
# #     es = EarlyStopping(patience=patience, mode="max")

# #     for epoch in range(1, epochs_p1 + 1):
# #         tr_loss, tr_acc = train_epoch(model, train_loader, criterion,
# #                                       optimizer, device, scaler)
# #         vl_loss, vl_acc = evaluate(model, val_loader, criterion, device)
# #         scheduler.step()

# #         history["train_loss"].append(tr_loss)
# #         history["train_acc"].append(tr_acc)
# #         history["val_loss"].append(vl_loss)
# #         history["val_acc"].append(vl_acc)

# #         print(f"  Epoch {epoch:>2}/{epochs_p1} | "
# #               f"Loss {tr_loss:.4f} | Train {tr_acc:.4f} | Val {vl_acc:.4f}", end="")
# #         if es(vl_acc, model):
# #             print("\n  🛑 Early stop (phase 1)")
# #             break

# #     es.restore_best(model)
# #     torch.save(model.state_dict(),
# #                os.path.join(save_dir, f"{model_name}_phase1.pth"))

# #     # ── Phase 2 — Fine-tune ───────────────────
# #     print(f"\n  {model_name}  |  Phase 2 — Fine-tuning")
# #     print(f"{'='*55}")

# #     # Unfreeze all parameters for fine-tuning
# #     for param in model.parameters():
# #         param.requires_grad = True

# #     optimizer = torch.optim.Adam(model.parameters(), lr=lr_finetune,
# #                                  weight_decay=1e-4)
# #     scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
# #         optimizer, T_max=epochs_ft, eta_min=lr_finetune * 0.01
# #     )
# #     es_ft = EarlyStopping(patience=patience, mode="max")

# #     for epoch in range(1, epochs_ft + 1):
# #         tr_loss, tr_acc = train_epoch(model, train_loader, criterion,
# #                                       optimizer, device, scaler)
# #         vl_loss, vl_acc = evaluate(model, val_loader, criterion, device)
# #         scheduler.step()

# #         history["train_loss"].append(tr_loss)
# #         history["train_acc"].append(tr_acc)
# #         history["val_loss"].append(vl_loss)
# #         history["val_acc"].append(vl_acc)

# #         print(f"  Epoch {epoch:>2}/{epochs_ft} | "
# #               f"Loss {tr_loss:.4f} | Train {tr_acc:.4f} | Val {vl_acc:.4f}", end="")
# #         if es_ft(vl_acc, model):
# #             print("\n  🛑 Early stop (fine-tune)")
# #             break

# #     es_ft.restore_best(model)
# #     best_path = os.path.join(save_dir, f"{model_name}_best.pth")
# #     torch.save(model.state_dict(), best_path)
# #     print(f"\n  💾 Saved → {best_path}")

# #     return history
# """
# utils.py — Training loop, evaluation, early stopping, checkpointing
# CPU and GPU compatible (without AMP)
# """

# import os
# import copy
# import torch
# import torch.nn as nn


# # ─────────────────────────────────────────────
# # Early Stopping
# # ─────────────────────────────────────────────
# class EarlyStopping:
#     def __init__(self, patience: int = 5, min_delta: float = 1e-4,
#                  mode: str = "max", verbose: bool = True):
#         self.patience = patience
#         self.min_delta = min_delta
#         self.mode = mode
#         self.verbose = verbose
#         self.counter = 0
#         self.best_score = None
#         self.stop = False
#         self.best_state = None

#     def __call__(self, score: float, model: nn.Module) -> bool:
#         improved = (
#             self.best_score is None or
#             (self.mode == "max" and score > self.best_score + self.min_delta) or
#             (self.mode == "min" and score < self.best_score - self.min_delta)
#         )

#         if improved:
#             self.best_score = score
#             self.best_state = copy.deepcopy(model.state_dict())
#             self.counter = 0

#             if self.verbose:
#                 print(f"   ✅ Improved → {score:.4f}")
#         else:
#             self.counter += 1

#             if self.verbose:
#                 print(f"   ⚠️ No improvement ({self.counter}/{self.patience})")

#             if self.counter >= self.patience:
#                 self.stop = True

#         return self.stop

#     def restore_best(self, model: nn.Module):
#         if self.best_state:
#             model.load_state_dict(self.best_state)
#             print("   🔄 Best weights restored.")


# # ─────────────────────────────────────────────
# # One training epoch
# # ─────────────────────────────────────────────
# def train_epoch(model, loader, criterion, optimizer, device):
#     model.train()

#     total_loss = 0.0
#     correct = 0
#     total = 0

#     for images, labels in loader:
#         images = images.to(device)
#         labels = labels.to(device)

#         optimizer.zero_grad()

#         logits = model(images)
#         loss = criterion(logits, labels)

#         loss.backward()

#         torch.nn.utils.clip_grad_norm_(
#             model.parameters(),
#             max_norm=1.0
#         )
# # 
#         optimizer.step()

#         total_loss += loss.item() * images.size(0)
#         correct += (logits.argmax(1) == labels).sum().item()
#         total += images.size(0)

#     return total_loss / total, correct / total


# # ─────────────────────────────────────────────
# # Evaluation
# # ─────────────────────────────────────────────
# @torch.no_grad()
# def evaluate(model, loader, criterion, device):
#     model.eval()

#     total_loss = 0.0
#     correct = 0
#     total = 0

#     for images, labels in loader:
#         images = images.to(device)
#         labels = labels.to(device)

#         logits = model(images)
#         loss = criterion(logits, labels)

#         total_loss += loss.item() * images.size(0)
#         correct += (logits.argmax(1) == labels).sum().item()
#         total += images.size(0)

#     return total_loss / total, correct / total


# # ─────────────────────────────────────────────
# # Full training routine
# # ─────────────────────────────────────────────
# def train_model(
#     model,
#     train_loader,
#     val_loader,
#     model_name: str,
#     save_dir: str,
#     device,
#     lr_phase1: float = 1e-3,
#     lr_finetune: float = 1e-5,
#     epochs_p1: int = 12,
#     epochs_ft: int = 8,
#     patience: int = 5,
#     unfreeze_all: bool = False,
# ):

#     os.makedirs(save_dir, exist_ok=True)

#     criterion = nn.CrossEntropyLoss(
#         label_smoothing=0.1
#     )

#     history = {
#         "train_loss": [],
#         "train_acc": [],
#         "val_loss": [],
#         "val_acc": []
#     }

#     # ─────────────────────────────────────────
#     # Phase 1
#     # ─────────────────────────────────────────
#     print(f"\n{'=' * 55}")
#     print(f"  {model_name} | Phase 1 — Head Training")
#     print(f"{'=' * 55}")

#     trainable_params = [
#         p for p in model.parameters()
#         if p.requires_grad
#     ]

#     optimizer = torch.optim.Adam(
#         trainable_params,
#         lr=lr_phase1,
#         weight_decay=1e-4
#     )

#     scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
#         optimizer,
#         T_max=epochs_p1,
#         eta_min=lr_phase1 * 0.01
#     )

#     es = EarlyStopping(
#         patience=patience,
#         mode="max"
#     )

#     for epoch in range(1, epochs_p1 + 1):

#         tr_loss, tr_acc = train_epoch(
#             model,
#             train_loader,
#             criterion,
#             optimizer,
#             device
#         )

#         vl_loss, vl_acc = evaluate(
#             model,
#             val_loader,
#             criterion,
#             device
#         )

#         scheduler.step()

#         history["train_loss"].append(tr_loss)
#         history["train_acc"].append(tr_acc)
#         history["val_loss"].append(vl_loss)
#         history["val_acc"].append(vl_acc)

#         print(
#             f"  Epoch {epoch:>2}/{epochs_p1} | "
#             f"Loss {tr_loss:.4f} | "
#             f"Train {tr_acc:.4f} | "
#             f"Val {vl_acc:.4f}",
#             end=""
#         )

#         if es(vl_acc, model):
#             print("\n  🛑 Early stop (phase 1)")
#             break

#     es.restore_best(model)

#     torch.save(
#         model.state_dict(),
#         os.path.join(save_dir, f"{model_name}_phase1.pth")
#     )

#     # ─────────────────────────────────────────
#     # Phase 2
#     # ─────────────────────────────────────────
#     print(f"\n{model_name} | Phase 2 — Fine-tuning")
#     print(f"{'=' * 55}")

#     for param in model.parameters():
#         param.requires_grad = True

#     optimizer = torch.optim.Adam(
#         model.parameters(),
#         lr=lr_finetune,
#         weight_decay=1e-4
#     )

#     scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
#         optimizer,
#         T_max=epochs_ft,
#         eta_min=lr_finetune * 0.01
#     )

#     es_ft = EarlyStopping(
#         patience=patience,
#         mode="max"
#     )

#     for epoch in range(1, epochs_ft + 1):

#         tr_loss, tr_acc = train_epoch(
#             model,
#             train_loader,
#             criterion,
#             optimizer,
#             device
#         )

#         vl_loss, vl_acc = evaluate(
#             model,
#             val_loader,
#             criterion,
#             device
#         )

#         scheduler.step()

#         history["train_loss"].append(tr_loss)
#         history["train_acc"].append(tr_acc)
#         history["val_loss"].append(vl_loss)
#         history["val_acc"].append(vl_acc)

#         print(
#             f"  Epoch {epoch:>2}/{epochs_ft} | "
#             f"Loss {tr_loss:.4f} | "
#             f"Train {tr_acc:.4f} | "
#             f"Val {vl_acc:.4f}",
#             end=""
#         )

#         if es_ft(vl_acc, model):
#             print("\n  🛑 Early stop (fine-tune)")
#             break

#     es_ft.restore_best(model)

#     best_path = os.path.join(
#         save_dir,
#         f"{model_name}_best.pth"
#     )

#     torch.save(
#         model.state_dict(),
#         best_path
#     )

#     print(f"\n💾 Saved → {best_path}")

#     return history