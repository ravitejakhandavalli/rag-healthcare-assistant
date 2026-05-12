package com.example.healthcarerag.api.v1;

import com.example.healthcarerag.application.AuthService;
import com.example.healthcarerag.audit.AuditOutcome;
import com.example.healthcarerag.audit.AuditService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Authentication")
@RestController
@RequestMapping("/api/v1/auth")
public class AuthController {

    private final AuthService authService;
    private final AuditService auditService;

    public AuthController(AuthService authService, AuditService auditService) {
        this.authService = authService;
        this.auditService = auditService;
    }

    @Operation(summary = "Authenticate and return a JWT access token")
    @PostMapping("/login")
    public AuthResponse login(@Valid @RequestBody AuthRequest request, HttpServletRequest servletRequest) {
        try {
            AuthResponse response = authService.login(request.email(), request.password());
            auditService.record("LOGIN", request.email(), AuditOutcome.SUCCESS, servletRequest);
            return response;
        } catch (RuntimeException ex) {
            auditService.record("LOGIN", request.email(), AuditOutcome.FAILURE, servletRequest);
            throw ex;
        }
    }
}
