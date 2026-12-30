# Aki-Kohaku Ladder
## Probe Depth and Exact Reconstruction of Quaternionic Tensors

Residual Chart Lab | Aki and ResiLab-Kohaku | v1.0.0 | Research draft, not peer reviewed

For a real tensor of length n over imaginary quaternions, which internal gaps must be probed to detect a difference? We present a decomposition by depth, position and spin. With independent pure probes and exact four-component measurements of a fixed input, the worst-case minimum for full reconstruction is ceil(3^n/4). At length five, 61 trials suffice. Omitting one specific trial from a larger four-direction grid leaves a two-dimensional kernel even after 255 measurements.

## アキちゃん琥珀ラダー

アキと琥珀の共同研究。どの隙間をどの向きで開くと違いが読めるかを扱う。有限長・同一入力・独立な純虚探針・四実成分の厳密な観測が前提。旧題の原稿と監査記録は当時の表記を保存した。全長証明の形式化と外部査読は未完。

- [Original paper / 日本語論文](proofs/baseline/research/aki-ladder/Aki-Ladder.pdf)
- [Theorem and proof](proofs/baseline/research/aki-ladder/THEOREM.md)
- [Proofs and reproduction guide](proofs/README.md)
- [Optimal measurements](proofs/OPTIMAL.md)
- [Direction requirements](directions/DIRECTIONS.md)
- [Loss of observations](directions/LOSS.md)
- [61-trial experiment](directions/README.md)

Run python -B verify_bundle.py --baseline in proofs. Add --lean with Lean 4.31.0 for the finite seed and axis checks. In directions run python -B verify61.py, python -B check_loss.py and python -B check_grid.py. Python 3.10+.

Related releases are Free Numbers Core (10.5281/zenodo.21328471) and Depth-Generated Geometry (10.5281/zenodo.22646591). Their identifiers belong to those records.
