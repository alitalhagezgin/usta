package com.example.library.controller;

import com.example.library.dto.LoanRequest;
import com.example.library.model.Loan;
import com.example.library.service.LoanService;
import jakarta.validation.Valid;
import java.util.List;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/loans")
public class LoanController {

    private final LoanService loanService;

    public LoanController(LoanService loanService) {
        this.loanService = loanService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Map<String, Object> borrow(@Valid @RequestBody LoanRequest request) {
        Loan loan = loanService.borrow(request.bookId(), request.memberId());
        return Map.of("loanId", loan.getId(), "dueAt", loan.getDueAt());
    }

    @PostMapping("/{id}/return")
    public Map<String, Object> giveBack(@PathVariable Long id) {
        Loan loan = loanService.giveBack(id);
        return Map.of("loanId", loan.getId(), "returnedAt", loan.getReturnedAt());
    }

    @GetMapping("/overdue")
    public List<Map<String, Object>> overdue() {
        return loanService.overdue().stream()
                .map(loan -> Map.<String, Object>of(
                        "loanId", loan.getId(),
                        "book", loan.getBook().getTitle(),
                        "member", loan.getMember().getEmail(),
                        "dueAt", loan.getDueAt()))
                .toList();
    }
}
