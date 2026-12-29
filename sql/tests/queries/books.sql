-- part book
b.id, b.title, b.price, a.name as author

-- The books of an author,
-- the newest first.
-- booksOf(author, most) -> many Book
select {book} from books b join authors a on a.id = b.author_id -- both are there
where a.id = :author order by b.id desc limit :most;

-- everyBook() -> many
select {book}, a.born from books b left join authors a on a.id = b.author_id order by b.id

-- addBook(author?, title, price) -> one
insert into books (author_id, title, price) values (:author, :title, :price) returning id

-- rename(id, title) -> count
update books set title = :title where id = :id and title <> :title

-- bornIn(name) -> maybe
select born from authors where name = :name

-- titled(titles) -> many
select title from books where title = any(:titles) and title <> 'it''s :not {a} parameter' order by title

-- howMany() -> one
select count(*) as "all!", max(title) as last from books

-- forget(ids)
delete from books where id = any(:ids)
