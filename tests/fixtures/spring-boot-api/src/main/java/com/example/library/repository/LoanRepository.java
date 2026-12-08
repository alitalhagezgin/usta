package com.example.library.repository;

import com.example.library.model.Loan;
import java.time.Instant;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;

public interface LoanRepository extends JpaRepository<Loan, Long> {

    long countByMemberIdAndReturnedAtIsNull(Long memberId);

    List<Loan> findByReturnedAtIsNullAndDueAtBefore(Instant now);
}
