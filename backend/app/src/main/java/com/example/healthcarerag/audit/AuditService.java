package com.example.healthcarerag.audit;

import jakarta.servlet.http.HttpServletRequest;
import java.time.Instant;
import java.util.UUID;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Service;

@Service
public class AuditService {

    private final AuditEventRepository repository;

    public AuditService(AuditEventRepository repository) {
        this.repository = repository;
    }

    public void record(String action, String resource, AuditOutcome outcome, HttpServletRequest request) {
        Authentication authentication = SecurityContextHolder.getContext().getAuthentication();
        String actor = authentication == null || authentication.getName() == null ? "anonymous" : authentication.getName();
        String ipAddress = request == null ? null : request.getRemoteAddr();
        repository.save(new AuditEvent(UUID.randomUUID(), actor, action, resource, outcome, ipAddress, Instant.now()));
    }
}
