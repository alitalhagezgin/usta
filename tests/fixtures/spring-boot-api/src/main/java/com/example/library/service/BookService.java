package com.example.library.service;

import com.example.library.dto.BookRequest;
import com.example.library.exception.BusinessRuleException;
import com.example.library.exception.NotFoundException;
import com.example.library.model.Book;
import com.example.library.repository.BookRepository;
import java.util.List;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class BookService {

    private final BookRepository bookRepository;

    public BookService(BookRepository bookRepository) {
        this.bookRepository = bookRepository;
    }

    @Transactional(readOnly = true)
    public List<Book> search(String query) {
        if (query == null || query.isBlank()) {
            return bookRepository.findAll();
        }
        return bookRepository.findByTitleContainingIgnoreCase(query);
    }

    @Transactional(readOnly = true)
    public Book get(Long id) {
        return bookRepository.findById(id)
                .orElseThrow(() -> new NotFoundException("Book " + id + " not found"));
    }

    @Transactional
    public Book create(BookRequest request) {
        bookRepository.findByIsbn(request.isbn()).ifPresent(existing -> {
            throw new BusinessRuleException("A book with ISBN " + request.isbn() + " already exists");
        });
        Book book = new Book(request.title(), request.author(), request.isbn(), request.copies());
        return bookRepository.save(book);
    }
}
