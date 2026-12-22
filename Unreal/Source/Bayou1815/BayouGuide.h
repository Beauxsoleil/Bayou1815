#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/HUD.h"
#include "BayouGuide.generated.h"

UCLASS()
class ABayouGuide : public APawn {
    GENERATED_BODY()
public:
    ABayouGuide();
    virtual void BeginPlay() override;
    virtual void Tick(float Dt) override;
    FString Instructions() const;
private:
    UPROPERTY() TObjectPtr<class UCameraComponent> Camera;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Pieces;
    UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Poses;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Water;
    enum class Mode { Pirogue, Walking, Flight };
    Mode State=Mode::Pirogue;
    FVector Boat=FVector::ZeroVector;
    float Course=0, BoatAngle=0, Speed=0, Clock=0, Cycle=0, Look=0, Tilt=-10, Zoom=1;
    bool FirstPerson=false, HiddenUI=false;
    int32 Check=0;
    FVector Landing() const;
    void Switch(Mode Next,FVector Where);
    void Pose(float Dt);
    void Control(FKey Key);
    TArray<FVector> Trunks;
};
UCLASS()
class ABayouMode : public AGameModeBase {
    GENERATED_BODY()
public:
    ABayouMode();
};
UCLASS()
class ABayouHUD : public AHUD {
    GENERATED_BODY()
public:
    virtual void DrawHUD() override;
};
