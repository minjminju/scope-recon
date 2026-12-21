from scope_recon.probe import ProbeResult, parse_httpx_json


def test_parse_httpx_json():
    output = (
            
'{"input":"api.example.com","status_code":200,"title":"API","tech":["nginx"]}\n\n'
'{"host":"www.example.com","status_code":204}'
             )
    result = parse_httpx_json(output)
    assert len(result) == 2
    assert result[0] == ProbeResult("api.example.com", 200, "API", ["nginx"])
    assert result[1] ==ProbeResult("www.example.com",204, "", [])