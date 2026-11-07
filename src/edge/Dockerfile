# Container edge L2 (proposal §4.6 "Deployment edge"): hanya runtime (ONNX Runtime + OpenCV), tanpa scikit-learn.
FROM python:3.12.10-slim
WORKDIR /app
COPY requirements-runtime.txt .
RUN pip install --no-cache-dir -r requirements-runtime.txt
COPY riverguard_edge ./riverguard_edge
USER nobody
ENTRYPOINT ["python", "-m", "riverguard_edge.node_l2"]
