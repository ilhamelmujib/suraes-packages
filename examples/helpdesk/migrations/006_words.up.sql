-- The words of a chunk now come from the app (`pkg.rag`), which takes them from a question the same way: "parcels" and
-- "parcel" are one word on both sides. Chunks from before keep the words they have until their article is written again.
alter table chunks alter column words drop expression;
