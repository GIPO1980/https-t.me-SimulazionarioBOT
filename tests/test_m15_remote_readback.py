import hashlib, json, sqlite3
import pytest
import m15_remote_readback as rb

def test_remote_readback_recomputes_bytes_and_checks_market_fabric(tmp_path,monkeypatch):
    payload=b"immutable-object-content"; digest=hashlib.sha256(payload).hexdigest()
    remote="mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/a.parquet"
    manifest_sha="a"*64
    db=tmp_path/"mf.sqlite"; c=sqlite3.connect(db)
    c.execute("CREATE TABLE data_manifests(manifest_sha256 TEXT,object_path TEXT,content_sha256 TEXT)")
    c.execute("INSERT INTO data_manifests VALUES(?,?,?)",(manifest_sha,remote,digest)); c.commit(); c.close()
    mf=tmp_path/"readback.json"
    mf.write_text(json.dumps({"schema_version":"1.0","remote_root":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE",
      "objects":[{"object_path":remote,"manifest_sha256":manifest_sha,"content_sha256":digest,"byte_size":len(payload)}]}))
    monkeypatch.setattr(rb.shutil,"which",lambda _: "/usr/bin/rclone")
    monkeypatch.setattr(rb,"_read_remote_sha256",lambda *a,**k:(digest,len(payload)))
    result=rb.verify_remote_manifest(mf,database_path=db)
    assert result["object_count"]==1 and result["verified_bytes"]==len(payload)
    assert result["read_only"] is True

def test_remote_readback_rejects_hash_mismatch(tmp_path,monkeypatch):
    remote="mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/a"
    mf=tmp_path/"readback.json"
    mf.write_text(json.dumps({"schema_version":"1.0","remote_root":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE",
      "objects":[{"object_path":remote,"manifest_sha256":"a"*64,"content_sha256":"b"*64}]}))
    monkeypatch.setattr(rb.shutil,"which",lambda _: "/usr/bin/rclone")
    monkeypatch.setattr(rb,"_read_remote_sha256",lambda *a,**k:("c"*64,5))
    with pytest.raises(rb.RemoteManifestError,match="sha256_mismatch"):
        rb.verify_remote_manifest(mf)

def test_remote_readback_rejects_path_escape(tmp_path,monkeypatch):
    mf=tmp_path/"readback.json"
    mf.write_text(json.dumps({"schema_version":"1.0","remote_root":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE",
      "objects":[{"object_path":"mega:DATA/SIMULAZIONARIO_EVIDENZE_CERTIFICATE/../escape",
      "manifest_sha256":"a"*64,"content_sha256":"b"*64}]}))
    monkeypatch.setattr(rb.shutil,"which",lambda _: "/usr/bin/rclone")
    with pytest.raises(rb.RemoteManifestError,match="outside_certified_root"):
        rb.verify_remote_manifest(mf)
