package com.example.library.service;

import com.example.library.exception.BusinessRuleException;
import com.example.library.exception.NotFoundException;
import com.example.library.model.Member;
import com.example.library.repository.MemberRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class MemberService {

    private final MemberRepository memberRepository;

    public MemberService(MemberRepository memberRepository) {
        this.memberRepository = memberRepository;
    }

    @Transactional
    public Member register(String name, String email) {
        memberRepository.findByEmail(email).ifPresent(existing -> {
            throw new BusinessRuleException("Email already registered");
        });
        return memberRepository.save(new Member(name, email));
    }

    @Transactional(readOnly = true)
    public Member get(Long id) {
        return memberRepository.findById(id)
                .orElseThrow(() -> new NotFoundException("Member " + id + " not found"));
    }
}
