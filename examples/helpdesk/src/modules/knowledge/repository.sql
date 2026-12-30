-- The SQL of the knowledge base.
-- import modules.knowledge.model.{Article}

-- addArticle(tenant, title, body, author?) -> one
insert into articles (tenant_id, title, body, author_id) values (:tenant, :title, :body, :author) returning id

-- addChunk(tenant, article, position, text, embedding, words)
insert into chunks (tenant_id, article_id, position, text, embedding, words) values (:tenant, :article, :position, :text, :embedding, array_to_tsvector(:words))

-- part article
select a.id, a.title, a.body,
    (select count(*) from chunks c where c.article_id = a.id) as "chunks!",
    to_char(a.created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as "created_at!"
from articles a

-- articles(tenant) -> many Article
{article} where a.tenant_id = :tenant order by a.title

-- article(tenant, id) -> maybe Article
{article} where a.tenant_id = :tenant and a.id = :id

-- How many there were: 1 or 0.
-- removeArticle(tenant, id) -> count
delete from articles where tenant_id = :tenant and id = :id

-- For `nearest`, before it in its transaction: without this the index gives its 40 nearest of every tenant, and
-- the filter keeps only this tenant's: often none (see migrations/004).
-- searchOn()
set local hnsw.iterative_scan = strict_order

-- The `k` chunks nearest to `v` (`<=>` is the cosine distance, served by HNSW).
-- nearest(tenant, v, k) -> many Hit
select c.id, c.article_id, a.title, c.text, 1 - (c.embedding <=> :v) as "score!"
from chunks c join articles a on a.id = c.article_id
where c.tenant_id = :tenant
order by c.embedding <=> :v
limit :k

-- The `k` chunks with most of `terms`, which are words with | between them (any of them: a question rarely has
-- all of them in one chunk).
-- keyword(tenant, terms, k) -> many Hit
select c.id, c.article_id, a.title, c.text, ts_rank(c.words, q)::float8 as "score!"
from chunks c join articles a on a.id = c.article_id, to_tsquery('simple', :terms) q
where c.tenant_id = :tenant and c.words @@ q
order by 5 desc
limit :k
