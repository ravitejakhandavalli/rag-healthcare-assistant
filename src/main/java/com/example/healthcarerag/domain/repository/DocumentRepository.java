package com.example.healthcarerag.domain.repository;

import com.example.healthcarerag.domain.model.Document;
import java.util.UUID;
import org.springframework.data.jpa.repository.JpaRepository;

public interface DocumentRepository extends JpaRepository<Document, UUID> {
}
