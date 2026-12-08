package com.example.library.service;

import com.example.library.exception.BusinessRuleException;
import com.example.library.exception.NotFoundException;
import com.example.library.model.Book;
import com.example.library.model.Loan;
import com.example.library.model.Member;
import com.example.library.repository.LoanRepository;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.List;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class LoanService {

    private final LoanRepository loanRepository;
    private final BookService bookService;
    private final MemberService memberService;
    private final Clock clock;
    private final int maxActiveLoans;
    private final int loanDays;

    public LoanService(
            LoanRepository loanRepository,
            BookService bookService,
            MemberService memberService,
            Clock clock,
            @Value("${library.max-active-loans}") int maxActiveLoans,
            @Value("${library.loan-days}") int loanDays) {
        this.loanRepository = loanRepository;
        this.bookService = bookService;
        this.memberService = memberService;
        this.clock = clock;
        this.maxActiveLoans = maxActiveLoans;
        this.loanDays = loanDays;
    }

    @Transactional
    public Loan borrow(Long bookId, Long memberId) {
        Member member = memberService.get(memberId);
        if (!member.isActive()) {
            throw new BusinessRuleException("Member is not active");
        }
        if (loanRepository.countByMemberIdAndReturnedAtIsNull(memberId) >= maxActiveLoans) {
            throw new BusinessRuleException("Member already has " + maxActiveLoans + " active loans");
        }

        Book book = bookService.get(bookId);
        if (book.getCopiesAvailable() <= 0) {
            throw new BusinessRuleException("No copies available");
        }
        book.setCopiesAvailable(book.getCopiesAvailable() - 1);

        Instant now = Instant.now(clock);
        return loanRepository.save(new Loan(book, member, now, now.plus(Duration.ofDays(loanDays))));
    }

    @Transactional
    public Loan giveBack(Long loanId) {
        Loan loan = loanRepository.findById(loanId)
                .orElseThrow(() -> new NotFoundException("Loan " + loanId + " not found"));
        if (loan.getReturnedAt() != null) {
            throw new BusinessRuleException("Loan already returned");
        }
        loan.markReturned(Instant.now(clock));
        Book book = loan.getBook();
        book.setCopiesAvailable(book.getCopiesAvailable() + 1);
        return loan;
    }

    @Transactional(readOnly = true)
    public List<Loan> overdue() {
        return loanRepository.findByReturnedAtIsNullAndDueAtBefore(Instant.now(clock));
    }
}
