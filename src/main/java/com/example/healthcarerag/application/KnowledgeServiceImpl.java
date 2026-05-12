package com.example.healthcarerag.application;

import com.example.healthcarerag.api.v1.AskResponse;
import com.example.healthcarerag.api.v1.HistoryItemResponse;
import com.example.healthcarerag.api.v1.IngestResponse;
import com.example.healthcarerag.domain.model.AppUser;
import com.example.healthcarerag.domain.model.Document;
import com.example.healthcarerag.domain.model.IngestStatus;
import com.example.healthcarerag.domain.model.RagInteraction;
import com.example.healthcarerag.domain.repository.AppUserRepository;
import com.example.healthcarerag.domain.repository.DocumentRepository;
import com.example.healthcarerag.domain.repository.RagInteractionRepository;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import org.springframework.cache.annotation.Cacheable;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
public class KnowledgeServiceImpl implements KnowledgeService {

    private final AppUserRepository users;
    private final DocumentRepository documents;
    private final RagInteractionRepository interactions;

    public KnowledgeServiceImpl(
            AppUserRepository users,
            DocumentRepository documents,
            RagInteractionRepository interactions
    ) {
        this.users = users;
        this.documents = documents;
        this.interactions = interactions;
    }

    @Override
    @Transactional
    public AskResponse ask(String email, String question) {
        AppUser user = users.findByEmail(email).orElseThrow();
        String answer = answerFor(question);
        RagInteraction interaction = interactions.save(new RagInteraction(UUID.randomUUID(), user, question, answer, Instant.now()));
        return new AskResponse(interaction.getId(), answer, interaction.getCreatedAt());
    }

    @Override
    @Transactional
    public IngestResponse ingest(String email, String title, String content) {
        AppUser user = users.findByEmail(email).orElseThrow();
        Document document = documents.save(new Document(UUID.randomUUID(), user, title, content, IngestStatus.RECEIVED, Instant.now()));
        return new IngestResponse(document.getId(), document.getStatus(), document.getCreatedAt());
    }

    @Override
    @Transactional(readOnly = true)
    public List<HistoryItemResponse> history(String email) {
        return interactions.findByUserEmailOrderByCreatedAtDesc(email).stream()
                .map(item -> new HistoryItemResponse(item.getId(), item.getQuestion(), item.getAnswer(), item.getCreatedAt()))
                .toList();
    }

    @Cacheable(cacheNames = "ragAnswers", key = "#question")
    public String answerFor(String question) {
        return "RAG response placeholder for: " + question;
    }
}
