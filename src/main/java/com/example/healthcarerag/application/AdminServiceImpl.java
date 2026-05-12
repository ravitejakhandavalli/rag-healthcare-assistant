package com.example.healthcarerag.application;

import com.example.healthcarerag.api.v1.ReindexResponse;
import java.time.Instant;
import java.util.UUID;
import org.springframework.stereotype.Service;

@Service
public class AdminServiceImpl implements AdminService {

    @Override
    public ReindexResponse reindex(String requestedBy) {
        return new ReindexResponse(UUID.randomUUID(), "REINDEX_REQUESTED", requestedBy, Instant.now());
    }
}
