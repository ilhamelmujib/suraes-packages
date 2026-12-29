-- The SQL of conversations and messages. Every query names its tenant, and runs inside Db.tenant, where row-level
-- security also hides the other tenants.
-- import pkg.helpdesk_api.{Conversation, Message}

-- The customer with this e-mail in the tenant, made if new; its id.
-- customer(tenant, name, email) -> one
insert into customers (tenant_id, name, email) values (:tenant, :name, :email)
on conflict (tenant_id, email) do update set name = excluded.name
returning id

-- createConversation(tenant, customer, subject) -> one
insert into conversations (tenant_id, customer_id, subject) values (:tenant, :customer, :subject) returning id

-- part conversation
select c.id, c.subject, c.status, cu.name as customer_name, cu.email as customer_email, c.assignee_id, a.name as assignee_name,
    (select m.body from messages m where m.conversation_id = c.id order by m.id desc limit 1) as last_message,
    to_char(c.created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as "created_at!",
    to_char(c.updated_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as "updated_at!"
from conversations c join customers cu on cu.id = c.customer_id left join agents a on a.id = c.assignee_id

-- conversation(tenant, id) -> maybe Conversation
{conversation} where c.tenant_id = :tenant and c.id = :id

-- The newest first; `status` "" for all.
-- conversations(tenant, status, most) -> many Conversation
{conversation} where c.tenant_id = :tenant and (:status::text = '' or c.status = :status)
order by c.updated_at desc, c.id desc
limit :most

-- part message
id, conversation_id, author_kind, author_name, body,
to_char(created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as "created_at!"

-- messages(tenant, conversation) -> many Message
select {message} from messages where tenant_id = :tenant and conversation_id = :conversation order by id

-- addMessage(tenant, conversation, kind, authorId, authorName, body) -> one Message
insert into messages (tenant_id, conversation_id, author_kind, author_id, author_name, body)
values (:tenant, :conversation, :kind, :authorId, :authorName, :body)
returning {message}

-- Sets the status and the assignee (nil: none) and marks the conversation as changed now.
-- update(tenant, id, status, assignee?)
update conversations set status = :status, assignee_id = :assignee, updated_at = now()
where tenant_id = :tenant and id = :id

-- agentExists(tenant, id) -> one
select exists(select from agents where tenant_id = :tenant and id = :id) as "exists!"

-- What the e-mail of an agent's reply needs; `later` are the messages written after it.
-- replyMail(tenant, message) -> maybe ReplyMail
select m.id as message_id, m.body, m.author_name, c.subject, c.id as conversation_id, cu.id as customer_id, cu.name as customer_name,
    cu.email as customer_email, t.name as tenant_name, t.widget_key,
    (select count(*) from messages n where n.conversation_id = m.conversation_id and n.id > m.id) as "later!"
from messages m join conversations c on c.id = m.conversation_id join customers cu on cu.id = c.customer_id
    join tenants t on t.id = m.tenant_id
where m.tenant_id = :tenant and m.id = :message and m.author_kind = 'agent'
