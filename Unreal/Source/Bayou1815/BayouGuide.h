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
    UPROPERTY() TObjectPtr<class AChalmette> Battle;
    UPROPERTY() TObjectPtr<class ALakeBorgne> Lake;
    void TestLake(APlayerController* PC);
    void Travel(int Route);
    int Port=0;
    bool ReadNotes=false, RouteCard=false;
    double Objective() const;
    void TestPorts(APlayerController* PC);
private:
    UPROPERTY() TObjectPtr<class UCameraComponent> Camera;
    UPROPERTY() TArray<TObjectPtr<class UStaticMeshComponent>> Pieces;
    UPROPERTY() TArray<TObjectPtr<UStaticMesh>> Poses;
    UPROPERTY() TObjectPtr<class UMaterialInstanceDynamic> Water;
    enum class Mode { Pirogue, Walking, Flight };
    Mode State=Mode::Pirogue;
    FVector Boat=FVector::ZeroVector;
    float BankAngle=0,ClimbAngle=0;
    float Course=0, BoatAngle=0, Speed=0, Clock=0, Cycle=0, Look=0, Tilt=-10, Zoom=1;
    bool FirstPerson=false, HiddenUI=false;
    int32 Check=0;
    FVector Landing() const;
    double Surface(FVector P) const;
    bool Blocked(FVector P) const;
    void TestJourney(APlayerController* PC);
    void Switch(Mode Next,FVector Where);
    void Pose(float Dt);
    void Control(FKey Key);
    TArray<FVector> Trunks;
    TArray<FBox> Buildings,Boats;
    bool Wharf(FVector P,double Extra=0) const;
    double Coast(FVector P) const;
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
