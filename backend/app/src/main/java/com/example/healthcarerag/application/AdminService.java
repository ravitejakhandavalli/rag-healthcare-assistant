package com.example.healthcarerag.application;

import com.example.healthcarerag.api.v1.ReindexResponse;

public interface AdminService {
    ReindexResponse reindex(String requestedBy);
}
