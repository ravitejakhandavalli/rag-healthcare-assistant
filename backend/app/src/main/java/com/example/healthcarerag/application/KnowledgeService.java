package com.example.healthcarerag.application;

import com.example.healthcarerag.api.v1.AskResponse;
import com.example.healthcarerag.api.v1.HistoryItemResponse;
import com.example.healthcarerag.api.v1.IngestResponse;
import java.util.List;

public interface KnowledgeService {
    AskResponse ask(String email, String question);

    IngestResponse ingest(String email, String title, String content);

    List<HistoryItemResponse> history(String email);
}
