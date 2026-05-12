package com.example.healthcarerag.api.v1;

import com.example.healthcarerag.application.AdminService;
import com.example.healthcarerag.audit.AuditOutcome;
import com.example.healthcarerag.audit.AuditService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Admin")
@RestController
@RequestMapping("/api/v1/admin")
@SecurityRequirement(name = "bearerAuth")
public class AdminController {

    private final AdminService adminService;
    private final AuditService auditService;

    public AdminController(AdminService adminService, AuditService auditService) {
        this.adminService = adminService;
        this.auditService = auditService;
    }

    @Operation(summary = "Request a full knowledge base reindex")
    @PostMapping("/reindex")
    @PreAuthorize("hasRole('ADMIN')")
    public ReindexResponse reindex(Authentication authentication, HttpServletRequest servletRequest) {
        ReindexResponse response = adminService.reindex(authentication.getName());
        auditService.record("ADMIN_REINDEX", response.jobId().toString(), AuditOutcome.SUCCESS, servletRequest);
        return response;
    }
}
