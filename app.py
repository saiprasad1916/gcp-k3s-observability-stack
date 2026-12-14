import logging

from fastapi import FastAPI, HTTPException
from opentelemetry import trace
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

# Application logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger("sample-api")

# OpenTelemetry configuration
resource = Resource.create({
    "service.name": "sample-python-api"
})

provider = TracerProvider(resource=resource)

exporter = OTLPSpanExporter(
    endpoint="otel-collector-opentelemetry-collector.monitoring.svc.cluster.local:4317",
    insecure=True
)

provider.add_span_processor(BatchSpanProcessor(exporter))
trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

# FastAPI application
app = FastAPI(title="Sample Monitoring API")

# Automatic HTTP request tracing
FastAPIInstrumentor.instrument_app(app)


@app.get("/health")
def health():
    logger.info("Health check requested")
    return {"status": "healthy"}


@app.get("/products")
def products():
    logger.info("Product list requested")

    with tracer.start_as_current_span("fetch-products"):
        return {
            "products": [
                {"id": 101, "name": "Laptop", "price": 55000},
                {"id": 102, "name": "Keyboard", "price": 1500},
                {"id": 103, "name": "Mouse", "price": 800}
            ]
        }


@app.get("/error")
def error():
    logger.error("Intentional test error generated")

    raise HTTPException(
        status_code=500,
        detail="Intentional test error"
    )
