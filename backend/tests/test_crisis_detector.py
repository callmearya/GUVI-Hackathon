from backend.services.crisis_detector import CrisisDetector


def test_crisis_detector_flags_high_risk():
    detector = CrisisDetector()
    assessment = detector.analyze('I want to end it all, I might kill myself tonight.', {})
    assert assessment.severity in {'high', 'critical'}
    assert 'kill myself' in assessment.indicators
    assert assessment.response_time_ms < 30000
