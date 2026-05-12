package com.example.healthcarerag.api.v1;

import com.example.healthcarerag.application.KnowledgeService;
import com.example.healthcarerag.audit.AuditOutcome;
import com.example.healthcarerag.audit.AuditService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.security.SecurityRequirement;
import io.swagger.v3.oas.annotations.tags.Tag;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import java.util.List;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@Tag(name = "Knowledge")
@RestController
@RequestMapping("/api/v1/knowledge")
@SecurityRequirement(name = "bearerAuth")
public class KnowledgeController {

    private final KnowledgeService knowledgeService;
    private final AuditService auditService;

    public KnowledgeController(KnowledgeService knowledgeService, AuditService auditService) {
        this.knowledgeService = knowledgeService;
        this.auditService = auditService;
    }

    @Operation(summary = "Ask a question against the knowledge base")
    @PostMapping("/ask")
    public AskResponse ask(@Valid @RequestBody AskRequest request, Authentication authentication, HttpServletRequest servletRequest) {
        AskResponse response = knowledgeService.ask(authentication.getName(), request.question());
        auditService.record("KNOWLEDGE_ASK", response.id().toString(), AuditOutcome.SUCCESS, servletRequest);
        return response;
    }

    @Operation(summary = "Ingest source content into the knowledge base")
    @PostMapping("/ingest")
    public IngestResponse ingest(@Valid @RequestBody IngestRequest request, Authentication authentication, HttpServletRequest servletRequest) {
        IngestResponse response = knowledgeService.ingest(authentication.getName(), request.title(), request.content());
        auditService.record("KNOWLEDGE_INGEST", response.id().toString(), AuditOutcome.SUCCESS, servletRequest);
        return response;
    }

    @Operation(summary = "List the authenticated user's knowledge question history")
    @GetMapping("/history")
    public List<HistoryItemResponse> history(Authentication authentication) {
        return knowledgeService.history(authentication.getName());
    }
}
