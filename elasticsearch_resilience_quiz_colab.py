# elasticsearch_resilience_quiz_colab.py
# Colab-compatible interactive quiz for Elasticsearch relevance, ingestion, integration,
# data modelling, performance, resilience, and observability.
#
# Usage in Google Colab:
# 1. Create a new Colab notebook.
# 2. Paste this entire file into one cell and run it.
# 3. Run: list_sections()
# 4. Run: run_quiz(count=10)
# 5. Run: run_quiz(section="Resilience patterns", count=8)
# 6. Run: review(section="Kafka to Elasticsearch ingestion")

from dataclasses import dataclass
from typing import Dict, List, Optional
import random
import textwrap


@dataclass
class Choice:
    key: str
    text: str
    explanation: str
    is_correct: bool = False


@dataclass
class Question:
    id: str
    section: str
    prompt: str
    choices: List[Choice]
    validation_links: List[str]


QUIZ: List[Question] = [
    Question(
        id="obs-001",
        section="Observability and search incidents",
        prompt="A search dashboard shows average latency of 220 ms, p95 of 1.4 s, and p99 of 6.0 s. What is the best interpretation?",
        choices=[
            Choice("A", "Search is healthy because the average is low.", "Not best. Average latency hides tail latency. A small but important group of users can be suffering while the average still looks acceptable."),
            Choice("B", "Search has a tail-latency problem even though the median or average may look acceptable.", "Correct. p95 and p99 show the slowest user experiences. Search workloads often have a wide latency distribution because query shapes vary dramatically.", True),
            Choice("C", "Elasticsearch must be out of disk space.", "Not enough evidence. Disk may be a cause, but p99 alone proves user impact, not the root cause."),
            Choice("D", "Kafka lag must be causing slow queries.", "Not best. Kafka lag explains freshness problems, not necessarily query execution latency."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://docs.datadoghq.com/service_level_objectives/",
        ],
    ),
    Question(
        id="obs-002",
        section="Observability and search incidents",
        prompt="Search API p99 is 4 seconds, but Elasticsearch `took` is usually 120 ms. Where should you investigate first?",
        choices=[
            Choice("A", "Elasticsearch query execution, because all search latency is Elasticsearch latency.", "Incorrect. Elasticsearch `took` is low, so most time is likely outside Elasticsearch."),
            Choice("B", "Node.js, gRPC queueing, serialization, retries, network latency, or downstream enrichment.", "Correct. End-to-end API latency includes work outside Elasticsearch. Compare spans across Node.js, gRPC, Elasticsearch, and response transformation.", True),
            Choice("C", "Increase Elasticsearch replicas immediately.", "Not best. Replicas do not fix application-side latency, serialization, or retry storms."),
            Choice("D", "Increase Kafka partitions.", "Not relevant unless the problem is ingestion lag or freshness."),
        ],
        validation_links=[
            "https://docs.datadoghq.com/tracing/trace_collection/trace_context_propagation/",
            "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/search-profile",
        ],
    ),
    Question(
        id="obs-003",
        section="Observability and search incidents",
        prompt="Kafka inventory consumer lag is 25 minutes, but Elasticsearch queries return in 100 ms. What is the main user risk?",
        choices=[
            Choice("A", "Search execution is slow.", "Not supported. Query latency is fast."),
            Choice("B", "Search freshness is bad; users may see stale inventory data.", "Correct. Kafka lag can mean Elasticsearch has old data even when queries execute quickly.", True),
            Choice("C", "The Node.js event loop is blocked.", "No evidence. Kafka lag does not prove Node.js event-loop delay."),
            Choice("D", "p99 latency must be high.", "No. The query can be fast and stale at the same time."),
        ],
        validation_links=[
            "https://kafka.apache.org/documentation/#monitoring",
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/indexing-speed",
        ],
    ),
    Question(
        id="obs-004",
        section="Observability and search incidents",
        prompt="Which monitor should usually page an on-call engineer?",
        choices=[
            Choice("A", "CPU above 80% once for one minute.", "Not best. CPU is diagnostic. Page on sustained user impact or imminent failure."),
            Choice("B", "p99 search latency above the SLO for 10 minutes with meaningful traffic.", "Correct. Sustained user-facing SLO breach is page-worthy.", True),
            Choice("C", "Average latency rose by 20 ms.", "Dashboard signal. It may matter later, but average latency alone is weak."),
            Choice("D", "One slow-log entry appeared.", "Dashboard/investigation signal, not usually a page by itself."),
        ],
        validation_links=[
            "https://docs.datadoghq.com/monitors/",
            "https://docs.datadoghq.com/service_level_objectives/",
        ],
    ),
    Question(
        id="obs-005",
        section="Observability and search incidents",
        prompt="A relevance release increases CTR by 5%, lowers zero-result rate, but raises p99 from 1.2 s to 5.5 s and timeout rate from 0.1% to 2%. What is the best conclusion?",
        choices=[
            Choice("A", "The release is successful because CTR improved.", "Not best. Relevance improvement does not excuse severe latency and timeout regression."),
            Choice("B", "The release failed completely and relevance data should be ignored.", "Too strong. Some features may be valuable but need optimization or selective rollout."),
            Choice("C", "The release improved relevance for successful searches but degraded latency and reliability; split or optimize the expensive parts.", "Correct. Quality and performance must both pass production budgets.", True),
            Choice("D", "Only Kafka lag matters here.", "No. The key evidence is p99 and timeout regression after the relevance change."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/docs/deploy-manage/monitor/logging-configuration/slow-logs",
        ],
    ),

    Question(
        id="rel-001",
        section="Relevance and query design",
        prompt="Which fields belong in Elasticsearch filter context rather than scored query clauses?",
        choices=[
            Choice("A", "tenantId, isActive, categoryId, availability, exact price ranges.", "Correct. Exact yes/no constraints should use filters because they do not need scoring.", True),
            Choice("B", "The user's full search text.", "Not best. User text usually contributes to relevance scoring."),
            Choice("C", "All fields, because scoring is always slow.", "Incorrect. Full-text relevance requires scoring where ranking matters."),
            Choice("D", "Only fields that are stored in MongoDB.", "Irrelevant. The choice depends on query semantics, not source database."),
        ],
        validation_links=[
            "https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl-bool-query.html",
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
        ],
    ),
    Question(
        id="rel-002",
        section="Relevance and query design",
        prompt="Why is searching across many fields often slower than searching one purpose-built `searchText` field?",
        choices=[
            Choice("A", "Elasticsearch cannot search more than one field.", "Incorrect. Elasticsearch can search many fields, but it costs more."),
            Choice("B", "Many-field search evaluates more field-level indexes, analyzers, clauses, and scoring paths.", "Correct. A purpose-built field moves predictable combination work to index time and reduces query-time work.", True),
            Choice("C", "Purpose-built fields always make relevance worse.", "Incorrect. They can improve relevance clarity when paired with explicit filters and boosts."),
            Choice("D", "Only keyword fields can be searched.", "Incorrect. Text fields are designed for full-text search."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/guide/en/elasticsearch/reference/current/copy-to.html",
        ],
    ),
    Question(
        id="rel-003",
        section="Relevance and query design",
        prompt="A query uses fuzziness across title, description, merchantText, attributes, brand, and category. p99 rises sharply. What is the best first optimization?",
        choices=[
            Choice("A", "Restrict fuzziness to the few fields where typo tolerance is most valuable and benchmark again.", "Correct. Fuzziness is expensive; applying it broadly can explode query cost." , True),
            Choice("B", "Add retries to the search API.", "Wrong direction. Retrying slow expensive queries increases load."),
            Choice("C", "Commit Kafka offsets earlier.", "Irrelevant and dangerous for ingestion correctness."),
            Choice("D", "Increase frontend timeout to 30 seconds.", "Not best. This hides the symptom and worsens resource consumption."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl-multi-match-query.html",
        ],
    ),

    Question(
        id="ing-001",
        section="Kafka to Elasticsearch ingestion",
        prompt="A Kafka consumer reads an event, commits the offset, then crashes before Elasticsearch accepts the write. What happened?",
        choices=[
            Choice("A", "The event will be redelivered automatically because Elasticsearch did not accept it.", "Incorrect. Kafka redelivery depends on committed offsets, not Elasticsearch state."),
            Choice("B", "The event may be lost from the Elasticsearch projection because Kafka believes it was consumed.", "Correct. Commit after durable handling, not before." , True),
            Choice("C", "The Elasticsearch document becomes searchable after refresh.", "Irrelevant. The write never succeeded."),
            Choice("D", "This is safe if the event is small.", "Incorrect. Size does not fix commit ordering."),
        ],
        validation_links=[
            "https://kafka.apache.org/documentation/#semantics",
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-bulk",
        ],
    ),
    Question(
        id="ing-002",
        section="Kafka to Elasticsearch ingestion",
        prompt="Why must Elasticsearch updates from Kafka be idempotent?",
        choices=[
            Choice("A", "Kafka can redeliver events after a consumer crash or failed offset commit.", "Correct. At-least-once processing means duplicates are possible; repeated processing must not corrupt state.", True),
            Choice("B", "Elasticsearch only accepts idempotent requests.", "Incorrect. Elasticsearch accepts many non-idempotent update scripts; correctness is the application's responsibility."),
            Choice("C", "Idempotency makes documents searchable immediately.", "Incorrect. Search visibility is controlled by refresh."),
            Choice("D", "Idempotency removes the need for monitoring.", "Incorrect. Monitoring is still required."),
        ],
        validation_links=[
            "https://kafka.apache.org/documentation/#semantics",
            "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/optimistic-concurrency-control",
        ],
    ),
    Question(
        id="ing-003",
        section="Kafka to Elasticsearch ingestion",
        prompt="Two systems update the same product document: pricing and inventory. What is the safest modelling pattern?",
        choices=[
            Choice("A", "Both services send full replacement documents whenever they have any change.", "Dangerous. A partial service can overwrite fields owned by another service."),
            Choice("B", "Use a deterministic document ID, source-owned subobjects, source-level versions, and partial/scripted updates.", "Correct. Each service owns its section and stale events can be no-oped." , True),
            Choice("C", "Use random document IDs for every event.", "Incorrect. This creates duplicates instead of one product projection."),
            Choice("D", "Disable version checks because Kafka always globally orders all topics.", "Incorrect. Kafka ordering is per partition, not global across all sources."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-update",
            "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/optimistic-concurrency-control",
            "https://kafka.apache.org/documentation/",
        ],
    ),
    Question(
        id="ing-004",
        section="Kafka to Elasticsearch ingestion",
        prompt="A Bulk API call returns HTTP 200. What must the consumer still do before committing offsets?",
        choices=[
            Choice("A", "Inspect each bulk item for item-level failures.", "Correct. The bulk request can succeed at HTTP level while individual operations fail.", True),
            Choice("B", "Commit all offsets immediately.", "Incorrect. This can lose failed items from the projection."),
            Choice("C", "Force refresh=true for every item.", "Not required for offset commit; write acceptance is enough."),
            Choice("D", "Delete the Kafka topic.", "Invalid and destructive."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-bulk",
            "https://kafka.apache.org/documentation/#semantics",
        ],
    ),
    Question(
        id="ing-005",
        section="Kafka to Elasticsearch ingestion",
        prompt="When is Elasticsearch `index` dangerous compared with `update`?",
        choices=[
            Choice("A", "When a service owns only part of a document but sends a full replacement document.", "Correct. `index` replacement can delete fields owned by other sources.", True),
            Choice("B", "When writing a complete rebuilt document during a controlled backfill.", "Not dangerous by itself. Full rebuilds are a valid use of `index` when the full document is known."),
            Choice("C", "When the document ID is deterministic.", "A deterministic ID is usually good."),
            Choice("D", "When Elasticsearch has replicas.", "Replicas do not change the semantics of full replacement."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-index",
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-update",
        ],
    ),

    Question(
        id="int-001",
        section="Integration contracts",
        prompt="Elasticsearch returns success for a write, but the next search does not find the document. What is the most likely explanation?",
        choices=[
            Choice("A", "The write was accepted but the index has not refreshed yet.", "Correct. Elasticsearch search is near real time; refresh controls search visibility.", True),
            Choice("B", "Elasticsearch cannot store the document.", "No. The write returned success."),
            Choice("C", "Kafka has deleted the event.", "Irrelevant to immediate search visibility after a successful write."),
            Choice("D", "The document ID must be random.", "Incorrect. Stable IDs are preferred for deterministic updates."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/manage-data/data-store/near-real-time-search",
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-get",
        ],
    ),
    Question(
        id="int-002",
        section="Integration contracts",
        prompt="When is `refresh=wait_for` justified?",
        choices=[
            Choice("A", "For every Kafka indexing event.", "Wasteful. Kafka consumers need write acceptance before offset commit, not immediate search visibility."),
            Choice("B", "When the next user-visible action is a search that must observe the write.", "Correct. `refresh=wait_for` is justified for true search-after-write flows." , True),
            Choice("C", "For every bulk backfill document.", "Usually wasteful and harmful to throughput."),
            Choice("D", "Whenever the API wants lower CPU usage.", "Incorrect. Waiting for refresh can increase latency and reduce throughput."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/refresh-parameter",
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-indices-refresh",
        ],
    ),
    Question(
        id="int-003",
        section="Integration contracts",
        prompt="What does a gRPC deadline protect?",
        choices=[
            Choice("A", "Only the client, because the server keeps running forever.", "Incomplete. Servers can observe cancellation and stop wasted work."),
            Choice("B", "Both caller and callee by bounding waiting time and cancelling work that is no longer useful.", "Correct. Deadlines prevent unbounded waits and wasted server resources." , True),
            Choice("C", "Only Elasticsearch refresh behavior.", "Irrelevant. gRPC deadlines concern RPC timing."),
            Choice("D", "Only TypeScript compile-time safety.", "Irrelevant."),
        ],
        validation_links=[
            "https://grpc.io/docs/guides/deadlines/",
            "https://grpc.io/docs/guides/cancellation/",
        ],
    ),
    Question(
        id="int-004",
        section="Integration contracts",
        prompt="Why can retries without idempotency corrupt data?",
        choices=[
            Choice("A", "The first attempt may have succeeded but the response was lost, so retrying can apply the business action twice.", "Correct. Examples include duplicate inventory reservations or double counter increments." , True),
            Choice("B", "Retries always make systems safer.", "Incorrect. Unsafe retries create retry storms or duplicate side effects."),
            Choice("C", "Elasticsearch rejects all retries.", "Incorrect."),
            Choice("D", "Kafka offsets prevent duplicate writes to Elasticsearch automatically.", "Incorrect. Kafka can redeliver; the sink operation must be safe."),
        ],
        validation_links=[
            "https://grpc.io/docs/guides/retry/",
            "https://kafka.apache.org/documentation/#semantics",
        ],
    ),
    Question(
        id="int-005",
        section="Integration contracts",
        prompt="A TypeScript DTO says `price: number`, but runtime data contains `\"price\": \"39.99\"`. Why did TypeScript not prevent it?",
        choices=[
            Choice("A", "TypeScript types are erased at runtime; runtime input still needs validation.", "Correct. TypeScript checks static code, not arbitrary runtime payloads." , True),
            Choice("B", "Elasticsearch automatically converts all strings to numbers safely.", "Incorrect. Dynamic mapping may infer wrong types, and mapping conflicts can occur."),
            Choice("C", "Protobuf field numbers repair JSON payloads.", "Incorrect."),
            Choice("D", "Kafka guarantees all payloads match TypeScript types.", "Incorrect."),
        ],
        validation_links=[
            "https://www.typescriptlang.org/docs/handbook/2/basic-types.html",
            "https://protobuf.dev/best-practices/dos-donts/",
            "https://www.elastic.co/docs/manage-data/data-store/mapping",
        ],
    ),

    Question(
        id="model-001",
        section="Elasticsearch data modelling",
        prompt="Why does Elasticsearch modelling start from search use cases rather than database normalization?",
        choices=[
            Choice("A", "Elasticsearch is a search projection optimized for retrieval, ranking, filtering, sorting, and aggregation.", "Correct. The document should contain the fields needed to answer search queries efficiently." , True),
            Choice("B", "Normalization is always bad in all systems.", "Incorrect. Normalization is useful for source-of-truth databases, but not always ideal for search."),
            Choice("C", "Elasticsearch performs relational joins automatically at query time.", "Incorrect. Design documents to avoid query-time joins for common search paths."),
            Choice("D", "Search relevance does not depend on data modelling.", "Incorrect. Mapping and modelling strongly influence relevance and speed."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/nested",
        ],
    ),
    Question(
        id="model-002",
        section="Elasticsearch data modelling",
        prompt="A document has offers: seller A price 100 and seller B price 200. A query for seller A and price 200 matches. What is likely wrong?",
        choices=[
            Choice("A", "The array was mapped as plain object, losing association between fields inside each object.", "Correct. Use `nested` when multiple conditions must match the same array element." , True),
            Choice("B", "The index has too many replicas.", "Irrelevant to query correctness."),
            Choice("C", "Kafka lag is too high.", "Not the likely cause of false matches inside arrays."),
            Choice("D", "The query needs refresh=true.", "Refresh controls visibility, not object association."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/reference/elasticsearch/mapping-reference/nested",
            "https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl-nested-query.html",
        ],
    ),
    Question(
        id="model-003",
        section="Elasticsearch data modelling",
        prompt="Why can too many dynamic fields become an operational problem?",
        choices=[
            Choice("A", "They can cause mapping explosion, higher heap pressure, slower searches, large cluster state, and indexing failures.", "Correct. Uncontrolled dynamic keys can become thousands of mapped fields." , True),
            Choice("B", "Elasticsearch requires every field to be dynamic.", "Incorrect. Explicit mappings are preferred for production search fields."),
            Choice("C", "Dynamic fields improve performance without limit.", "Incorrect. They can harm performance and stability."),
            Choice("D", "Only MongoDB is affected by dynamic fields.", "Incorrect. Elasticsearch mapping explosion is an Elasticsearch operational issue."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/troubleshoot/elasticsearch/mapping-explosion",
            "https://www.elastic.co/docs/manage-data/data-store/mapping",
        ],
    ),
    Question(
        id="model-004",
        section="Elasticsearch data modelling",
        prompt="How do aliases reduce risk during mapping changes?",
        choices=[
            Choice("A", "Applications use a stable logical name while a new physical index can be built, validated, switched, and rolled back.", "Correct. Aliases decouple application code from physical index names." , True),
            Choice("B", "Aliases allow any existing field type to be changed in place.", "Incorrect. Many mapping changes still require a new index and reindex/replay."),
            Choice("C", "Aliases prevent all slow queries.", "Incorrect. They reduce migration risk, not query cost directly."),
            Choice("D", "Aliases remove the need for validation before release.", "Incorrect. Validation is still essential."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/manage-data/data-store/aliases",
            "https://www.elastic.co/docs/manage-data/data-store/mapping/update-mappings-examples",
        ],
    ),
    Question(
        id="model-005",
        section="Elasticsearch data modelling",
        prompt="How do MongoDB change streams differ from polling a collection?",
        choices=[
            Choice("A", "Change streams emit resumable change events, while polling repeatedly queries for changed documents and can miss deletes without extra design.", "Correct. Change streams support resume tokens and event-driven processing." , True),
            Choice("B", "Polling is always more correct than change streams.", "Incorrect. Polling is simpler but has freshness, delete, and checkpoint risks."),
            Choice("C", "Change streams are the same as Elasticsearch refresh.", "Incorrect. They are MongoDB change notification mechanisms."),
            Choice("D", "Polling requires no index and no checkpoint.", "Incorrect. Production polling needs indexed queries and careful checkpointing."),
        ],
        validation_links=[
            "https://www.mongodb.com/docs/manual/changestreams/",
            "https://www.mongodb.com/docs/manual/administration/change-streams-production-recommendations/",
        ],
    ),

    Question(
        id="perf-001",
        section="Performance tuning",
        prompt="What is the correct first step before tuning search performance?",
        choices=[
            Choice("A", "Add replicas immediately.", "Not best. Replicas may not address the real bottleneck."),
            Choice("B", "Find where time is spent using user-facing latency, traces, Elasticsearch timing, slow logs, queues, and resource metrics.", "Correct. Tune the proven bottleneck, not a guessed one." , True),
            Choice("C", "Increase heap to almost all pod memory.", "Dangerous. Elasticsearch needs filesystem cache."),
            Choice("D", "Increase every timeout.", "Wrong. Longer timeouts can worsen resource buildup."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/docs/reference/elasticsearch/rest-apis/search-profile",
        ],
    ),
    Question(
        id="perf-002",
        section="Performance tuning",
        prompt="When can replicas improve search throughput?",
        choices=[
            Choice("A", "When read traffic is limited by too few shard copies and nodes are underused.", "Correct. Replicas can distribute read load across more shard copies." , True),
            Choice("B", "Always, because replicas make queries cheaper.", "Incorrect. Each shard copy still performs the query work."),
            Choice("C", "When the bottleneck is a bad fuzzy query across many fields.", "Not best. Fix query design first."),
            Choice("D", "When write throughput is the bottleneck.", "Often wrong. More replicas can increase write work."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/search-speed",
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/indexing-speed",
        ],
    ),
    Question(
        id="perf-003",
        section="Performance tuning",
        prompt="Why can one huge bulk request be worse than many measured bulk requests?",
        choices=[
            Choice("A", "It can create memory spikes, long request times, expensive retries, and a large failure blast radius.", "Correct. Bulk size should be benchmarked and bounded." , True),
            Choice("B", "Elasticsearch does not support bulk requests.", "Incorrect. Bulk API is supported and useful."),
            Choice("C", "Small requests are always better than bulk.", "Incorrect. Single-document indexing is usually inefficient; measured bulk is better."),
            Choice("D", "Bulk requests remove the need to inspect item-level failures.", "Incorrect. Item-level response inspection is mandatory."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/api/doc/elasticsearch/operation/operation-bulk",
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/indexing-speed",
        ],
    ),
    Question(
        id="perf-004",
        section="Performance tuning",
        prompt="A backfill indexes 100 million documents into a new index. What replica strategy may improve throughput during the controlled load?",
        choices=[
            Choice("A", "Use replicas=0 during the initial bulk load, then restore required replicas after indexing and validation.", "Correct for controlled initial loads where availability constraints allow it." , True),
            Choice("B", "Use replicas=10 during the load to make writes faster.", "Incorrect. More replicas usually increase write replication work."),
            Choice("C", "Delete all aliases before backfill.", "Not necessary and risky."),
            Choice("D", "Use refresh=true for every document.", "Usually harmful to indexing throughput."),
        ],
        validation_links=[
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/indexing-speed",
            "https://www.elastic.co/docs/manage-data/data-store/aliases",
        ],
    ),

    Question(
        id="res-001",
        section="Resilience patterns",
        prompt="What is the difference between timeout, retry, and circuit breaker?",
        choices=[
            Choice("A", "Timeout bounds waiting, retry repeats transient failures, circuit breaker stops calls to a dependency that is already failing.", "Correct. These are separate controls and should be composed carefully." , True),
            Choice("B", "They are three names for the same thing.", "Incorrect. Confusing them causes cascading failure."),
            Choice("C", "Retry is always safer than timeout.", "Incorrect. Unsafe retries can amplify outages."),
            Choice("D", "Circuit breakers make deadlines unnecessary.", "Incorrect. Individual calls still need time bounds."),
        ],
        validation_links=[
            "https://grpc.io/docs/guides/deadlines/",
            "https://grpc.io/docs/guides/retry/",
            "https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker",
        ],
    ),
    Question(
        id="res-002",
        section="Resilience patterns",
        prompt="What does a bulkhead look like in a Node.js search service?",
        choices=[
            Choice("A", "Separate connection pools, queues, worker limits, concurrency limits, circuit breakers, or deployments for different workloads/dependencies.", "Correct. The goal is resource isolation so one dependency cannot consume all capacity." , True),
            Choice("B", "One shared unlimited Promise.all for every dependency.", "Incorrect. One slow dependency can consume the whole request path."),
            Choice("C", "Only adding more CPU to every pod.", "Not sufficient. Resource isolation is the point."),
            Choice("D", "Removing all timeouts.", "Incorrect and dangerous."),
        ],
        validation_links=[
            "https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead",
            "https://grpc.io/docs/guides/deadlines/",
        ],
    ),
    Question(
        id="res-003",
        section="Resilience patterns",
        prompt="Why should a Kubernetes liveness probe not fail merely because Elasticsearch is briefly slow?",
        choices=[
            Choice("A", "Liveness failure restarts the container; Elasticsearch slowness does not mean the Node.js process is dead.", "Correct. Use readiness, circuit breakers, timeouts, and alerts for dependency degradation." , True),
            Choice("B", "Kubernetes ignores liveness probes.", "Incorrect. Liveness probes can restart containers."),
            Choice("C", "Elasticsearch should never be monitored.", "Incorrect. Monitor Elasticsearch through service metrics and dependency health, not liveness restarts."),
            Choice("D", "Readiness and liveness are identical.", "Incorrect. Readiness controls traffic; liveness controls restart."),
        ],
        validation_links=[
            "https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/",
        ],
    ),
    Question(
        id="res-004",
        section="Resilience patterns",
        prompt="Why is exponential backoff with jitter safer than tight retry loops?",
        choices=[
            Choice("A", "It reduces pressure on an already failing dependency and prevents synchronized retry waves.", "Correct. Jitter spreads retries; backoff gives recovery time." , True),
            Choice("B", "It guarantees every retry succeeds.", "Incorrect. It improves safety but does not guarantee success."),
            Choice("C", "It removes the need for idempotency.", "Incorrect. Retried operations still need idempotency when side effects are possible."),
            Choice("D", "It should retry forever.", "Incorrect. Retries must be bounded by attempts and deadlines."),
        ],
        validation_links=[
            "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/",
            "https://www.elastic.co/docs/deploy-manage/production-guidance/optimize-performance/indexing-speed",
        ],
    ),
    Question(
        id="res-005",
        section="Resilience patterns",
        prompt="When can a cache make an incident worse?",
        choices=[
            Choice("A", "When hot keys expire together, stale correctness-critical data is served, transient errors are cached, or the cache becomes a hard dependency.", "Correct. Caches need explicit TTL, miss, invalidation, and failure behavior." , True),
            Choice("B", "Never. Caches always improve resilience.", "Incorrect. Poor caches amplify incidents."),
            Choice("C", "Only when Redis is written in TypeScript.", "Irrelevant."),
            Choice("D", "Only when Elasticsearch has zero replicas.", "Incorrect. Cache failure modes are independent of replica count."),
        ],
        validation_links=[
            "https://aws.amazon.com/builders-library/caching-challenges-and-strategies/",
            "https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/",
        ],
    ),
]


def _wrap(text: str, width: int = 96) -> str:
    return "\n".join(textwrap.wrap(text, width=width, replace_whitespace=False))


def list_sections() -> None:
    """Print available quiz sections."""
    sections = sorted({q.section for q in QUIZ})
    print("Available sections:\n")
    for section in sections:
        count = sum(q.section == section for q in QUIZ)
        print(f"- {section} ({count} questions)")


def list_questions(section: Optional[str] = None) -> None:
    """List question IDs and prompts."""
    questions = [q for q in QUIZ if section is None or q.section == section]
    if not questions:
        print("No questions found for that section.")
        return
    for q in questions:
        print(f"{q.id} [{q.section}] {q.prompt}")


def show_question(q: Question, reveal: bool = False) -> None:
    """Display one question. If reveal=True, show explanations and links."""
    print("=" * 100)
    print(f"{q.id} | {q.section}")
    print("-" * 100)
    print(_wrap(q.prompt))
    print()
    for c in q.choices:
        marker = "" if not reveal else (" ✓" if c.is_correct else "")
        print(f"{c.key}. {c.text}{marker}")
    if reveal:
        print("\nExplanations:")
        for c in q.choices:
            verdict = "Correct" if c.is_correct else "Not best"
            print(f"\n{c.key}. {verdict}: {_wrap(c.explanation)}")
        print("\nValidation links:")
        for link in q.validation_links:
            print(f"- {link}")
    print()


def review(section: Optional[str] = None) -> None:
    """Review questions with correct answers and explanations."""
    questions = [q for q in QUIZ if section is None or q.section == section]
    if not questions:
        print("No questions found for that section.")
        return
    for q in questions:
        show_question(q, reveal=True)


def run_quiz(section: Optional[str] = None, count: Optional[int] = None, shuffle: bool = True, seed: Optional[int] = None) -> None:
    """
    Run an interactive multiple-choice quiz.

    Args:
        section: optional exact section name. Use list_sections() first.
        count: optional number of questions.
        shuffle: shuffle question order.
        seed: optional random seed for repeatable order.
    """
    rng = random.Random(seed)
    questions = [q for q in QUIZ if section is None or q.section == section]
    if not questions:
        print("No questions found. Use list_sections() to inspect section names.")
        return
    if shuffle:
        rng.shuffle(questions)
    if count is not None:
        questions = questions[:count]

    score = 0
    total = len(questions)
    missed: List[Question] = []

    print(f"Starting quiz: {total} question(s)")
    if section:
        print(f"Section: {section}")
    print("Type A/B/C/D. Type q to quit.\n")

    for idx, q in enumerate(questions, start=1):
        print("=" * 100)
        print(f"Question {idx}/{total} | {q.id} | {q.section}")
        print("-" * 100)
        print(_wrap(q.prompt))
        print()
        for c in q.choices:
            print(f"{c.key}. {c.text}")
        answer = input("\nYour answer: ").strip().upper()
        if answer == "Q":
            print("Quiz stopped.")
            break
        selected = next((c for c in q.choices if c.key == answer), None)
        correct = next(c for c in q.choices if c.is_correct)
        print()
        if selected is None:
            print("Invalid answer. Counted as incorrect.")
            missed.append(q)
        elif selected.is_correct:
            print("Correct.")
            score += 1
        else:
            print(f"Incorrect. Correct answer: {correct.key}")
            missed.append(q)

        print("\nAnswer explanations:")
        for c in q.choices:
            verdict = "Correct" if c.is_correct else "Not best"
            print(f"\n{c.key}. {verdict}: {_wrap(c.explanation)}")
        print("\nValidation links:")
        for link in q.validation_links:
            print(f"- {link}")
        print()

    attempted = score + len(missed)
    print("=" * 100)
    print(f"Score: {score}/{attempted if attempted else total}")
    if attempted:
        print(f"Percent: {score / attempted * 100:.1f}%")
    if missed:
        print("\nMissed questions for review:")
        for q in missed:
            correct = next(c for c in q.choices if c.is_correct)
            print(f"- {q.id}: correct answer {correct.key} — {correct.text}")


def export_markdown(path: str = "elasticsearch_resilience_quiz.md") -> None:
    """Export the full quiz with explanations to Markdown."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Elasticsearch Resilience Quiz\n\n")
        for q in QUIZ:
            f.write(f"## {q.id} — {q.section}\n\n")
            f.write(f"{q.prompt}\n\n")
            for c in q.choices:
                suffix = " **(correct)**" if c.is_correct else ""
                f.write(f"- **{c.key}.** {c.text}{suffix}\n")
            f.write("\n### Explanations\n\n")
            for c in q.choices:
                verdict = "Correct" if c.is_correct else "Not best"
                f.write(f"- **{c.key}. {verdict}:** {c.explanation}\n")
            f.write("\n### Validation links\n\n")
            for link in q.validation_links:
                f.write(f"- {link}\n")
            f.write("\n")
    print(f"Exported markdown to {path}")


print("Loaded Elasticsearch resilience quiz.")
print("Run list_sections(), run_quiz(count=10), review(), or export_markdown().")
