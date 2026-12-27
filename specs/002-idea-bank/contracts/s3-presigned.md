# S3 Presigned URL Contract: Idea Reference Files

**Feature**: 002-idea-bank
**Bucket**: `IdeaReferencesBucket` (`auropost-{stage}-idea-references-{accountId}`)

---

## Upload Flow (Browser → S3)

```
1. Browser → POST /ideas/{idea_id}/reference-files/presigned-url
   Body: { file_name, file_type, file_size }

2. Lambda → valida constraints (tipo, tamanho, limite de 5 arquivos)
   Lambda → cria IdeaReferenceFile no banco (com s3_key gerado)
   Lambda → gera presigned PUT URL (boto3, expiração 5 min)
   Lambda → retorna { upload_url, s3_key, file_id, expires_in }

3. Browser → PUT {upload_url}
   Headers: Content-Type: {file_type}
   Body: binary file content
   (sem Authorization header — a autenticação está na URL assinada)

4. S3 → retorna 200 OK ao browser
5. Browser → notifica sucesso ao usuário (arquivo já está disponível)
```

---

## S3 Key Structure

```
{workspace_id}/{idea_id}/{file_id}/{sanitized_filename}
```

**Exemplo**:
```
550e8400-e29b-41d4-a716-446655440000/
  7c9e6679-7425-40de-944b-e07fc1f90ae7/
    3f7e3f4a-8b8c-4a2e-9f3d-1a2b3c4d5e6f/
      moodboard-campanha-verao.png
```

---

## Permissões IAM Necessárias

```yaml
# Adição ao sls/config/role.yml
- Effect: Allow
  Action:
    - s3:PutObject
    - s3:DeleteObject
    - s3:GetObject
  Resource:
    Fn::Join:
      - ""
      - - Fn::GetAtt: [IdeaReferencesBucket, Arn]
        - "/*"
- Effect: Allow
  Action:
    - s3:ListBucket
  Resource:
    Fn::GetAtt: [IdeaReferencesBucket, Arn]
```

---

## IdeaReferencesBucket Resource (sls/resources/IdeaReferencesBucket.yml)

```yaml
IdeaReferencesBucket:
  Type: AWS::S3::Bucket
  DeletionPolicy: ${self:custom.cfnDeletionPolicy.${self:provider.stage}, 'Delete'}
  Properties:
    BucketName: ${self:service}-${self:provider.stage}-idea-references-${aws:accountId}
    OwnershipControls:
      Rules:
        - ObjectOwnership: BucketOwnerEnforced
    PublicAccessBlockConfiguration:
      BlockPublicAcls: true
      IgnorePublicAcls: true
      BlockPublicPolicy: true
      RestrictPublicBuckets: true
    CorsConfiguration:
      CorsRules:
        - AllowedHeaders: ["*"]
          AllowedMethods: [PUT, GET, HEAD]
          AllowedOrigins:
            - http://localhost:5173
            - https://dxxxxxxxxxxxx.cloudfront.net
          MaxAge: 300
    LifecycleConfiguration:
      Rules:
        - Id: delete-incomplete-multipart-uploads
          Status: Enabled
          AbortIncompleteMultipartUpload:
            DaysAfterInitiation: 1
```

> **Nota**: O bucket é privado — sem `BucketPolicy` pública. Acesso de leitura é via presigned GET URL gerada on-demand quando o frontend precisa exibir os arquivos.

---

## Geração de Presigned URL no Backend

```python
# Exemplo de uso no service.py
import boto3
import os

s3_client = boto3.client("s3", region_name="sa-east-1")
IDEA_REFERENCES_BUCKET = os.environ["IDEA_REFERENCES_BUCKET"]

def generate_upload_url(s3_key: str, file_type: str, expires_in: int = 300) -> str:
    return s3_client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": IDEA_REFERENCES_BUCKET,
            "Key": s3_key,
            "ContentType": file_type,
        },
        ExpiresIn=expires_in,
    )

def generate_download_url(s3_key: str, expires_in: int = 3600) -> str:
    return s3_client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": IDEA_REFERENCES_BUCKET,
            "Key": s3_key,
        },
        ExpiresIn=expires_in,
    )
```

---

## Variável de Ambiente

```yaml
# sls/config/env.yml — adicionar:
IDEA_REFERENCES_BUCKET: !Ref IdeaReferencesBucket
```
