# Elasticsearch Resilience Quiz

Interactive Google Colab quiz for practising Elasticsearch, Kafka, Kubernetes, gRPC, Node.js, TypeScript, MongoDB, and Datadog concepts.

## Summary

This repository contains a standalone Colab-friendly Python quiz runner for practising search and distributed-systems judgement. It focuses on real engineering trade-offs across Elasticsearch relevance, ingestion pipelines, schema evolution, performance tuning, observability, and resilience patterns such as retries, timeouts, circuit breakers, backoff, bulkheads, probes, and caching.

## Purpose

This quiz helps engineers test practical judgement around:

- Elasticsearch relevance and query design
- Kafka-to-Elasticsearch ingestion
- Mapping changes and schema drift
- Data modelling for search
- Search performance tuning
- Observability and incident diagnosis
- Circuit breakers, retries, timeouts, bulkheads, backoff, probes, and caching

Each question includes multiple-choice answers, detailed explanations, and validation links to official documentation.

## How to run in Google Colab

Create a new blank Colab notebook, upload the Python file, then run:

```python
%run elasticsearch_resilience_quiz_colab.py
```

List sections:

```python
list_sections()
```

Run a random quiz:

```python
run_quiz(count=10)
```

Run a specific section:

```python
run_quiz(section="Resilience patterns", count=8)
```

Review explanations:

```python
review()
```

Export all questions to Markdown:

```python
export_markdown()
```

## Files

- `elasticsearch_resilience_quiz_colab.py` - standalone quiz runner for Google Colab.

## Intended Audience

Engineers preparing for or working in search, marketplace, platform, backend, or distributed-systems teams using Elasticsearch and event-driven indexing.
