package com.example.library.service;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

import com.example.library.exception.BusinessRuleException;
import com.example.library.model.Book;
import com.example.library.model.Loan;
import com.example.library.model.Member;
import com.example.library.repository.LoanRepository;
import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

class LoanServiceTest {

    private final LoanRepository loanRepository = mock(LoanRepository.class);
    private final BookService bookService = mock(BookService.class);
    private final MemberService memberService = mock(MemberService.class);
    private final Clock clock = Clock.fixed(Instant.parse("2026-01-01T10:00:00Z"), ZoneOffset.UTC);

    private LoanService loanService;

    @BeforeEach
    void setUp() {
        loanService = new LoanService(loanRepository, bookService, memberService, clock, 3, 14);
        when(loanRepository.save(any(Loan.class))).thenAnswer(invocation -> invocation.getArgument(0));
    }

    @Test
    void borrowDecrementsAvailableCopies() {
        Book book = new Book("Dune", "Frank Herbert", "9780441172719", 2);
        when(memberService.get(1L)).thenReturn(new Member("Ada", "ada@example.com"));
        when(bookService.get(10L)).thenReturn(book);

        Loan loan = loanService.borrow(10L, 1L);

        assertThat(book.getCopiesAvailable()).isEqualTo(1);
        assertThat(loan.getDueAt()).isEqualTo(Instant.parse("2026-01-15T10:00:00Z"));
    }

    @Test
    void borrowFailsWhenMemberHasTooManyLoans() {
        when(memberService.get(1L)).thenReturn(new Member("Ada", "ada@example.com"));
        when(loanRepository.countByMemberIdAndReturnedAtIsNull(1L)).thenReturn(3L);

        assertThatThrownBy(() -> loanService.borrow(10L, 1L))
                .isInstanceOf(BusinessRuleException.class);
    }
}
