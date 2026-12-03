// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/// @title EvidenceRegistry — on-chain attestation for scored prediction-market evidence
/// @notice Direction A of the Arbitrum Open House Dubai buildathon.
///  An evidence item is attested only after the off-chain scorer gives it
///  >= 10/12 with no veto criterion at 0 (see scorer/scorer.py). The
///  contract stores the content hash of the note + CSV, the score, the
///  market it belongs to and the direction — so anyone can verify later
///  that a given score was claimed for a given piece of evidence, without
///  trusting the agent. It is deliberately NOT a prediction market and
///  holds no funds: attestation only.
/// @dev Deploy target: Arbitrum Sepolia for the demo, Arbitrum One for the
///  submission. No admin keys, no upgradeability, no fees.
contract EvidenceRegistry {
    struct Attestation {
        bytes32 evidenceHash; // keccak256(note text + csv bytes)
        bytes32 marketId;     // keccak256(market address / slug, chain-agnostic)
        bool directionYes;    // true = evidence points Yes, false = No
        uint8 score;          // 0..12, must be >= 10
        address submitter;
        uint64 timestamp;
    }

    uint8 public constant MIN_SCORE = 10;
    uint8 public constant MAX_SCORE = 12;

    Attestation[] public attestations;
    mapping(bytes32 => bool) public attested; // evidenceHash -> already stored

    event EvidenceAttested(
        uint256 indexed id,
        bytes32 indexed evidenceHash,
        bytes32 indexed marketId,
        bool directionYes,
        uint8 score,
        address submitter
    );

    error ScoreTooLow(uint8 score);
    error ScoreTooHigh(uint8 score);
    error AlreadyAttested(bytes32 evidenceHash);

    /// @param evidenceHash keccak256 of the full evidence note + CSV.
    /// @param marketId keccak256 of the market identifier (any chain/market).
    function attest(bytes32 evidenceHash, bytes32 marketId, bool directionYes, uint8 score)
        external
        returns (uint256 id)
    {
        if (score < MIN_SCORE) revert ScoreTooLow(score);
        if (score > MAX_SCORE) revert ScoreTooHigh(score);
        if (attested[evidenceHash]) revert AlreadyAttested(evidenceHash);

        id = attestations.length;
        attestations.push(Attestation({
            evidenceHash: evidenceHash,
            marketId: marketId,
            directionYes: directionYes,
            score: score,
            submitter: msg.sender,
            timestamp: uint64(block.timestamp)
        }));
        attested[evidenceHash] = true;
        emit EvidenceAttested(id, evidenceHash, marketId, directionYes, score, msg.sender);
    }

    function count() external view returns (uint256) {
        return attestations.length;
    }
}
