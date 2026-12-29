-- The SQL of attachments.
-- import modules.attachments.model.{Attachment}

-- part attachment
id, conversation_id, author_kind, author_name, filename, content_type, size, width, height, thumb_key is not null as "ready!",
to_char(created_at at time zone 'UTC', 'YYYY-MM-DD"T"HH24:MI:SS"Z"') as "created_at!"

-- add(tenant, conversation, kind, author, filename, contentType, size, width, height, key) -> one Attachment
insert into attachments (tenant_id, conversation_id, author_kind, author_name, filename, content_type, size, width, height, original_key)
values (:tenant, :conversation, :kind, :author, :filename, :contentType, :size, :width, :height, :key)
returning {attachment}

-- list(tenant, conversation) -> many Attachment
select {attachment} from attachments where tenant_id = :tenant and conversation_id = :conversation order by id

-- stored(tenant, id) -> maybe Stored
select conversation_id, content_type, original_key, thumb_key from attachments where tenant_id = :tenant and id = :id

-- setThumb(tenant, id, key) -> maybe Attachment
update attachments set thumb_key = :key where tenant_id = :tenant and id = :id returning {attachment}
